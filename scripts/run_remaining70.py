"""Run the remaining official CAD tasks serially through the E06 agent and verifier."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
import tomllib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bridge/windows'))
from job_relay import relay

def linux(path):
    path=path.resolve()
    return '/mnt/'+path.drive[0].lower()+'/'+path.as_posix()[3:]

def remaining(dataset):
    prior=json.loads((ROOT/'docs/presentation/geotree_create30_results.json').read_text(encoding='utf-8'))['rows']
    completed={row['task'] for row in prior}
    queue=[]
    for task in sorted(dataset.iterdir()):
        if not (task/'task.toml').is_file():continue
        config=tomllib.loads((task/'task.toml').read_text(encoding='utf-8'))
        if task.name in completed:continue
        if not re.fullmatch(r'freecad-[a-f0-9]{10,11}',task.name):raise ValueError(task.name)
        if config['verifier']['environment_mode']!='separate':raise ValueError(task.name)
        artifacts=sorted(config['artifacts'])
        if artifacts==['/app/answer.py','/app/answer_base.FCStd','/app/answer_edit.FCStd']:
            queue.append((task,'edit',None))
        elif artifacts==['/app/answer.FCStd','/app/answer.py']:
            drawings=list((task/'environment').glob('*.png'))
            if len(drawings)!=1:raise ValueError(task.name)
            queue.append((task,'drawing',drawings[0].name))
        else:raise ValueError(task.name)
    if len(completed)!=30 or [sum(kind==target for _,kind,_ in queue) for target in ('edit','drawing')]!=[30,40]:
        raise ValueError('unexpected task coverage')
    return queue

def deepseek_relay(mailbox,proc,deadline):
    sys.path.insert(0,str(ROOT))
    from studio.backend.deepseek import call
    for turn in range(4):
        request=mailbox/f'observation-{turn}.json'
        while not request.is_file():
            if (mailbox/'terminal.json').exists() or proc.poll() is not None:return
            if time.time()>=deadline:raise TimeoutError('trial_deadline')
            time.sleep(.4)
        obs=json.loads(request.read_text())['observation']
        action,usage,_=call('Return one JSON action under the GeoTree script policy. Observation: '+json.dumps(obs),lambda *_:None)
        if (mailbox/'terminal.json').exists():return
        temp=mailbox/f'action-{turn}.tmp'
        temp.write_text(json.dumps(dict(action=action,usage=usage)),encoding='utf-8')
        temp.replace(mailbox/f'action-{turn}.json')

def execute(task,kind,drawing,output,harbor,provider,use_prior=True):
    trial='l-'+secrets.token_hex(8)+'-l1'
    work=output/task.name/trial
    work.mkdir(parents=True)
    run=work/'runtime'
    mailbox=run/'l'/trial/'mailbox'
    mailbox.parent.mkdir(parents=True)
    prior_scripts=sorted((output/task.name).glob('*/jobs/*/*/artifacts/**/answer.py'),key=lambda p:p.stat().st_mtime)
    public=task/'instruction.md'
    deadline=time.time()+2600
    env=dict(GEOTREE_RUN_ROOT=linux(run),GEOTREE_L_TRIAL=trial,GEOTREE_L_DEADLINE=str(deadline),
             E06_PUBLIC=linux(public),E06_PUBLIC_SHA=hashlib.sha256(public.read_bytes()).hexdigest(),
             E06_TASK_KIND=kind,E06_DRAWING=drawing or '',E06_VALIDATOR_HINT='1',
             PYTHONPATH=linux(ROOT/'src')+':'+linux(ROOT),LITELLM_LOCAL_MODEL_COST_MAP='True')
    if use_prior and prior_scripts:env['E06_PRIOR_SCRIPT']=linux(prior_scripts[-1])
    args=['wsl','-d','Ubuntu','--cd',linux(ROOT),'--','env',*[f'{key}={value}' for key,value in env.items()],
          harbor,'run','-p',linux(task),'-e','docker','-a','studio.benchmark.e06_agent:RecoveryAgent',
          '--n-concurrent','1','--n-attempts','1','--max-retries','0','--jobs-dir',linux(work/'jobs'),'--job-name',trial]
    error=None
    with (work/'harbor.log').open('wb') as log:
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        try:
            while not mailbox.is_dir() and proc.poll() is None and time.time()<deadline:
                time.sleep(1)
            if mailbox.is_dir():
                if provider=='codex':relay(trial,work/'relay',deadline,mailbox)
                else:deepseek_relay(mailbox,proc,deadline)
        except Exception as exc:
            error=str(exc)
            if mailbox.is_dir():(mailbox/'relay-error.json').write_text(json.dumps({'error':type(exc).__name__}))
        rc=proc.wait(timeout=max(660,deadline-time.time()+660))
    results=list((work/'jobs'/trial).glob('*/result.json'))
    result=json.loads(results[0].read_text()) if len(results)==1 else {}
    reward=((result.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    if result.get('verifier_environment_mode')!='separate' or type(reward) not in (int,float) or not math.isfinite(reward):
        reward=None
    exc=result.get('exception_info') or {}
    terminal=json.loads((mailbox/'terminal.json').read_text()).get('status') if (mailbox/'terminal.json').exists() else None
    status='SCORED' if reward is not None and not error and not exc and rc==0 else 'FAILED'
    row=dict(task=task.name,kind=kind,status=status,reward=reward,terminal=terminal,exit_code=rc,
             error=error or exc.get('exception_type'),path=str(work))
    (work/'summary.json').write_text(json.dumps(row,indent=2),encoding='utf-8')
    return row

def completed(output,task,min_reward=None):
    for path in (output/task.name).glob('*/summary.json'):
        row=json.loads(path.read_text())
        if min_reward is not None:
            if row['status']=='SCORED' and row['reward']>=min_reward:return True
            continue
        if row['status']=='SCORED':
            return True
    return False

def main():
    p=argparse.ArgumentParser()
    p.add_argument('dataset',type=Path)
    p.add_argument('--output',type=Path,default=ROOT/'.geotree/remaining70')
    p.add_argument('--harbor',default=linux(ROOT.parent/'GeoTree-latest/.venv/bin/harbor'))
    p.add_argument('--task',action='append')
    p.add_argument('--list',action='store_true')
    p.add_argument('--provider',choices=('codex','deepseek'),default='codex')
    p.add_argument('--rerun-create',action='store_true')
    p.add_argument('--min-reward',type=float)
    p.add_argument('--fresh-script',action='store_true',help='Build from the task specification without loading a prior script')
    a=p.parse_args()
    if a.rerun_create:
        if not a.task:p.error('--rerun-create requires explicit task IDs')
        prior=json.loads((ROOT/'docs/presentation/geotree_create30_results.json').read_text(encoding='utf-8'))['rows']
        if not set(a.task)<={row['task'] for row in prior}:p.error('expected archived Create-30 task IDs')
        queue=[(a.dataset/task,'create',None) for task in a.task]
    else:queue=remaining(a.dataset)
    if a.list:
        for task,kind,_ in queue:print(task.name,kind)
        return
    if a.provider=='deepseek' and (not os.getenv('DEEPSEEK_API_KEY') or os.getenv('GEOTREE_DEEPSEEK_APPROVED')!='1'):p.error('configure DeepSeek in the process environment')
    if a.provider=='deepseek' and any(drawing for task,kind,drawing in queue if not a.task or task.name in a.task):p.error('this DeepSeek adapter supports text tasks only; use Codex for drawing tasks')
    a.output=a.output.resolve()
    a.output.mkdir(parents=True,exist_ok=True)
    os.environ['GEOTREE_L_RUN_APPROVED']='EXPLICIT_PAIR_APPROVAL'
    selected={task.name for task,_,_ in queue}
    if a.task and not set(a.task)<=selected:p.error('task outside remaining queue')
    for task,kind,drawing in queue:
        if a.task and task.name not in a.task:continue
        if completed(a.output,task,a.min_reward):continue
        print('START',task.name,kind,flush=True)
        row=execute(task,kind,drawing,a.output,a.harbor,a.provider,use_prior=not a.fresh_script)
        records={}
        for path in sorted(a.output.glob('*/*/summary.json'),key=lambda path:path.stat().st_mtime):
            saved=json.loads(path.read_text())
            current=records.get(saved['task'])
            if current is None or current['status']!='SCORED' or (
                saved['status']=='SCORED' and saved['reward']>=current['reward']
            ):
                records[saved['task']]=saved
        temp=a.output/'scores.tmp'
        with temp.open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader();writer.writerows(records[key] for key in sorted(records))
        temp.replace(a.output/'scores.csv')
        print(json.dumps(row),flush=True)
        if row['error']=='codex_usage_limit':
            raise SystemExit(75)
        if row['status']=='FAILED' and row['terminal'] in (None,'error','runtime_error'):
            raise SystemExit('Infrastructure failure. Inspect trial logs before continuing.')

if __name__=='__main__':main()
