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
    import urllib.request, urllib.error
    from datetime import datetime, timezone
    calls=[]
    ledger=mailbox/'request-ledger.jsonl'
    def record(event):
        with ledger.open('a',encoding='utf-8') as stream:
            stream.write(json.dumps(event,ensure_ascii=False)+'\n')
    def transport(request, timeout):
        started_at=datetime.now(timezone.utc).isoformat()
        record({'event':'http_attempt_started','at':started_at})
        try:
            response=urllib.request.urlopen(request, timeout=timeout)
        except Exception as exc:
            record({'event':'http_attempt_error','at':datetime.now(timezone.utc).isoformat(),'error_type':type(exc).__name__})
            raise
        record({'event':'http_response_opened','at':datetime.now(timezone.utc).isoformat(),'status':response.status})
        return response
    for turn in range(4):
        request=mailbox/f'observation-{turn}.json'
        while not request.is_file():
            if (mailbox/'terminal.json').exists() or proc.poll() is not None:return calls
            if time.time()>=deadline:raise TimeoutError('trial_deadline')
            time.sleep(1)
        obs=json.loads(request.read_text())['observation']
        prompt = (
            'Return one JSON object with exactly four string fields: request_id, action, code, reason. '
            'Copy request_id exactly from the observation. action must be run_freecad or done. '
            'Put the complete FreeCAD Python script in code, never in script. '
            'For done, code must be an empty string. Follow the observation script policy. '
            'Return JSON only. Observation: '+json.dumps(obs,ensure_ascii=False)
        )
        started=time.monotonic()
        try:
            for retry_group in range(3):
                try:
                    action,usage,model=call(prompt,lambda *_:None,transport=transport,key=os.environ['DEEPSEEK_API_KEY'])
                    break
                except urllib.error.HTTPError as exc:
                    if exc.code not in (408,429,500,502,503,504) or retry_group==2: raise
                    delay=(30,60)[retry_group]
                except (OSError,TimeoutError) as exc:
                    if retry_group==2: raise
                    delay=(30,60)[retry_group]
                except RuntimeError as exc:
                    if 'missing completion' not in str(exc) or retry_group==2: raise
                    delay=(30,60)[retry_group]
                record({'event':'retry_group_wait','at':datetime.now(timezone.utc).isoformat(),'group':retry_group+1,'delay_seconds':delay})
                end=min(deadline,json.loads(request.read_text()).get('deadline',deadline))
                if time.time()+delay>=end or (mailbox/'terminal.json').exists(): raise TimeoutError('model_deadline')
                time.sleep(delay)
            record({'event':'model_completed','at':datetime.now(timezone.utc).isoformat(),'model':model,'usage':usage})
        finally:
            calls.append(round(time.monotonic()-started,3))
        if isinstance(action,dict):
            action = dict(action)
            if 'script' in action and 'code' not in action:
                action['code'] = action.pop('script')
            action.setdefault('request_id',obs['request_id'])
            action.setdefault('reason','DeepSeek action')
        if (mailbox/'terminal.json').exists():return calls
        temp=mailbox/f'action-{turn}.tmp'
        temp.write_text(json.dumps(dict(action=action,usage=usage)),encoding='utf-8')
        temp.replace(mailbox/f'action-{turn}.json')
    return calls

CLAUDE_AGENT_SEC=9000          # official CAD Bench V3 agent time limit
CLAUDE_BUILD_ALLOWANCE=3600    # image build and setup happen outside the agent limit

def execute(task,kind,drawing,output,harbor,provider,use_prior=True,agent_instruction=None):
    started=time.monotonic()
    request_times=[]
    preparation_seconds=None
    trial='l-'+secrets.token_hex(8)+'-l1'
    work=output/task.name/trial
    work.mkdir(parents=True)
    run=work/'runtime'
    mailbox=run/'l'/trial/'mailbox'
    mailbox.parent.mkdir(parents=True)
    prior_scripts=sorted((output/task.name).glob('*/jobs/*/*/artifacts/**/answer.py'),key=lambda p:p.stat().st_mtime)
    public=task/'instruction.md'
    claude=provider=='claude'
    if claude and kind!='create':raise ValueError('the Claude path supports text create tasks only')
    deadline=time.time()+(CLAUDE_AGENT_SEC+CLAUDE_BUILD_ALLOWANCE if claude else 2600)
    agent='studio.benchmark.claude_agent:ClaudeAgent' if claude else 'studio.benchmark.e06_agent:RecoveryAgent'
    env=dict(GEOTREE_RUN_ROOT=linux(run),GEOTREE_L_TRIAL=trial,GEOTREE_L_DEADLINE=str(deadline),
             E06_PUBLIC=linux(public),E06_PUBLIC_SHA=hashlib.sha256(public.read_bytes()).hexdigest(),
             E06_TASK_KIND=kind,E06_DRAWING=drawing or '',E06_VALIDATOR_HINT='1',
             PYTHONPATH=linux(ROOT/'src')+':'+linux(ROOT),LITELLM_LOCAL_MODEL_COST_MAP='True',
             E06_AGENT_INSTRUCTION='',E06_AGENT_INSTRUCTION_SHA='')
    if agent_instruction is not None:
        if kind!='create' or provider=='claude':raise ValueError('optional instruction requires the Create recovery agent')
        supplied=work/'agent-instruction.md'
        supplied.write_text(agent_instruction,encoding='utf-8')
        env['E06_AGENT_INSTRUCTION']=linux(supplied)
        env['E06_AGENT_INSTRUCTION_SHA']=hashlib.sha256(supplied.read_bytes()).hexdigest()
    if use_prior and prior_scripts:env['E06_PRIOR_SCRIPT']=linux(prior_scripts[-1])
    if claude:env['E06_AGENT_SEC']=str(CLAUDE_AGENT_SEC)
    args=['wsl','-d','Ubuntu','--cd',linux(ROOT),'--','env',*[f'{key}={value}' for key,value in env.items()],
          harbor,'run','-p',linux(task),'-e','docker','-a',agent,
          '--n-concurrent','1','--n-attempts','1','--max-retries','0','--jobs-dir',linux(work/'jobs'),'--job-name',trial]
    error=None
    with (work/'harbor.log').open('wb') as log:
        child_env=os.environ.copy()
        for secret_name in ('DEEPSEEK_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN'):
            child_env.pop(secret_name,None)
        child_env['WSLENV']=':'.join(part for part in child_env.get('WSLENV','').split(':') if part.split('/')[0] not in ('DEEPSEEK_API_KEY','ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN'))
        proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,env=child_env)
        try:
            while not mailbox.is_dir() and proc.poll() is None and time.time()<deadline:
                time.sleep(1)
            if mailbox.is_dir():
                preparation_seconds=round(time.monotonic()-started,3)
                if provider=='codex':relay(trial,work/'relay',deadline,mailbox)
                elif provider=='claude':
                    from claude_job_relay import relay as claude_relay
                    claude_relay(trial,work/'relay',deadline,mailbox,alive=lambda:proc.poll() is None)
                else:
                    # provider=='deepseek' only. Feature list -> constrained script -> targeted repair;
                    # GEOTREE_DEEPSEEK_FEATURE_PIPELINE=0 restores the legacy single-prompt relay.
                    from deepseek_feature_relay import enabled as feature_pipeline,deepseek_feature_relay
                    if feature_pipeline():
                        request_times=deepseek_feature_relay(mailbox,proc,deadline,instruction=public.read_text(encoding='utf-8').strip(),edit=kind=='edit')
                    else:request_times=deepseek_relay(mailbox,proc,deadline)
        except Exception as exc:
            error=type(exc).__name__
            if mailbox.is_dir():(mailbox/'relay-error.json').write_text(json.dumps({'error':type(exc).__name__}))
        rc=proc.wait(timeout=max(660,deadline-time.time()+660))
    results=list((work/'jobs'/trial).glob('*/result.json'))
    result=json.loads(results[0].read_text()) if len(results)==1 else {}
    reward=((result.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    if result.get('verifier_environment_mode')!='separate' or type(reward) not in (int,float) or not math.isfinite(reward):
        reward=None
    if kind=='create' and agent_instruction is not None:
        artifacts=list((work/'jobs'/trial).glob('*/artifacts/**/answer.FCStd'))
        if not any(p.is_file() and p.stat().st_size for p in artifacts):
            reward=None
    exc=result.get('exception_info') or {}
    terminal=json.loads((mailbox/'terminal.json').read_text()).get('status') if (mailbox/'terminal.json').exists() else None
    status='SCORED' if reward is not None and not error and not exc and rc==0 else 'FAILED'
    row=dict(task=task.name,kind=kind,status=status,reward=reward,terminal=terminal,exit_code=rc,
             error=error or exc.get('exception_type'),path=str(work))
    (work/'timing.json').write_text(json.dumps(dict(total_seconds=round(time.monotonic()-started,3),preparation_seconds=preparation_seconds,deepseek_requests=len(request_times),deepseek_request_seconds=request_times),indent=2),encoding='utf-8')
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
    p.add_argument('--provider',choices=('codex','deepseek','claude'),default='codex')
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
    if a.provider=='claude':
        from claude_studio_bridge import executable
        from claude_job_relay import subscription_ready
        exe=executable()
        if not exe or not subscription_ready(exe):p.error('Claude Code subscription login required')
    if a.provider=='claude' and any(drawing for task,kind,drawing in queue if not a.task or task.name in a.task):p.error('Claude relay supports text tasks only')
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
