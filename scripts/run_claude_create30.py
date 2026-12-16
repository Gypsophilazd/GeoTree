"""GeoTree Agent + Claude Code (subscription) on CAD Bench V3 Create-30.

Claude Code is only GeoTree's decision provider (bridge/windows/claude_job_relay.py).
GeoTree's Harbor agent (studio.benchmark.e06_agent:RecoveryAgent) keeps observation,
action validation, FreeCAD execution and feedback; Harbor's separate verifier scores.

Rules fixed by this script:
  * fresh output directory, one trial per task, no prior script, serial (1 worker), Harbor retry=0;
  * no resampling by score. A trial is voided and re-run ONLY if (a) the Claude usage limit interrupted it,
    (b) the login was missing before any decision, or (c) no model request was ever made (infrastructure).
    The rule ignores any reward; the voided trial is kept in <task>/_void/ and logged;
  * on a Claude usage limit the queue stops (exit 75); run the same command again later to resume;
  * raw reward and aggregate reward are kept apart: unscored = null, aggregate counts it as 0.
"""
import argparse,csv,datetime,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'bridge/windows'))
from run_deepseek_create30 import task_ids,DATASET,HARBOR
from run_remaining70 import execute,CLAUDE_AGENT_SEC
import claude_job_relay as cr
from claude_studio_bridge import executable

FROZEN=['bridge/windows/claude_job_relay.py','bridge/windows/claude_studio_bridge.py','bridge/windows/claude-cad-role.md','studio/benchmark/claude_agent.py',
        'scripts/run_claude_create30.py','scripts/run_remaining70.py','scripts/run_deepseek_create30.py',
        'studio/benchmark/e06_agent.py','src/geotree/enhanced_agent_l.py','src/geotree/nosearch.py',
        'src/geotree/paired_agent.py','src/geotree/decision_bridge.py']
BUDGET=dict(decisions=None,cad_runs=None,token_budget=None,model_call_timeout_s=None,cad_exec_timeout_s=60,agent_time_limit_s=CLAUDE_AGENT_SEC,
            max_output_tokens=int(cr.LEAN_ENV['CLAUDE_CODE_MAX_OUTPUT_TOKENS']),concurrency=1,harbor_n_attempts=1,harbor_max_retries=0,model_call_retries=0,prior_script=False)

def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def jread(p,default=None):
    try:return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError,ValueError):return default
def log(out,event,**kw):
    with (out/'run-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(dict(time=now(),event=event,**kw),ensure_ascii=False)+'\n')

def cli_version(exe):
    r=subprocess.run([exe,'--version'],capture_output=True,timeout=30,env=cr.clean_env(),creationflags=cr.NO_WINDOW)
    return r.stdout.decode('utf-8','replace').strip()

def trials(out,task):
    d=out/task
    return sorted([p for p in d.iterdir() if p.is_dir() and p.name!='_void'],key=lambda p:p.stat().st_mtime) if d.is_dir() else []

def usage(work):
    rel=work/'relay';calls=sorted(rel.glob('usage-*.json')) if rel.is_dir() else []
    started=len(list(rel.glob('request-started-*.json'))) if rel.is_dir() else 0
    u=dict(model_requests_started=started,model_calls_completed=len(calls),uncached_input_tokens=0,cache_creation_tokens=0,cache_read_tokens=0,output_tokens=0,cli_cost_estimate_usd=0.0,models=set())
    for p in calls:
        d=jread(p,{});raw=d.get('raw_usage') or {}
        u['uncached_input_tokens']+=int(raw.get('input_tokens') or 0);u['cache_creation_tokens']+=int(raw.get('cache_creation_input_tokens') or 0)
        u['cache_read_tokens']+=int(raw.get('cache_read_input_tokens') or 0);u['output_tokens']+=int(raw.get('output_tokens') or 0)
        u['cli_cost_estimate_usd']+=float(d.get('total_cost_usd_cli_estimate') or 0);u['models'].update((d.get('modelUsage') or {}).keys())
    u['total_tokens']=u['uncached_input_tokens']+u['cache_creation_tokens']+u['cache_read_tokens']+u['output_tokens']
    u['models']=';'.join(sorted(u['models']))
    u['decisions_delivered']=len(list(rel.glob('action-*.json'))) if rel.is_dir() else 0
    u['output_limit_continuations']=sum(p.read_text(encoding='utf-8',errors='replace').count('Output token limit hit') for p in rel.glob('events-*.jsonl')) if rel.is_dir() else 0
    return u

def artifacts(work):
    found={n:[str(p) for p in work.glob(f'jobs/*/*/artifacts/**/{n}')] for n in ('answer.py','answer.FCStd')}
    return {('has_'+n.replace('.','_')):bool(v) for n,v in found.items()}

def row_for(task,work):
    s=jread(work/'summary.json');t=jread(work/'timing.json',{})
    rel_err=jread(work/'relay'/'relay-error.json',{}) or {}
    if s is None:return dict(task=task,status='RUNNING_OR_INTERRUPTED',raw_reward=None,reward_for_aggregate=None,trial_path=str(work))
    reward=s.get('reward')
    status='SCORED' if reward is not None else 'UNSCORED'
    if rel_err.get('error')=='UsageLimit':status='PAUSED_QUOTA'  # not final: re-run after the limit resets
    row=dict(task=task,status=status,run_status=s.get('status'),raw_reward=reward,
             reward_for_aggregate=None if status=='PAUSED_QUOTA' else reward if reward is not None else 0.0,terminal=s.get('terminal'),exit_code=s.get('exit_code'),
             error=s.get('error'),relay_error=(rel_err.get('error','')+': '+rel_err.get('detail','')).strip(': ') or None,
             wall_seconds=t.get('total_seconds'),preparation_seconds=t.get('preparation_seconds'),trial_path=str(work),**artifacts(work),**usage(work))
    return row

def void_reason(work):
    """Score-independent rules, fixed before the run."""
    rel=work/'relay'
    err=(jread(rel/'relay-error.json',{}) or {}).get('error') if rel.is_dir() else None
    if err=='UsageLimit':return 'interrupted_by_usage_limit'
    if rel.is_dir() and list(rel.glob('action-*.json')):return None
    if err=='PermissionError':return 'no_decision_delivered:'+err
    if not (rel.is_dir() and list(rel.glob('request-started-*.json'))):return 'no_model_request:infrastructure'
    return None

def report(out,tasks):
    rows=[]
    for task in tasks:
        ts=trials(out,task)
        if len(ts)>1:raise RuntimeError('multiple non-void trials for '+task)
        rows.append(row_for(task,ts[0]) if ts else dict(task=task,status='PENDING',raw_reward=None,reward_for_aggregate=None))
    scored=[r['raw_reward'] for r in rows if r['status']=='SCORED']
    final=[r for r in rows if r['status'] in ('SCORED','UNSCORED')]
    cfg=jread(out/'run-config.json',{})
    ov=dict(updated=now(),label=cfg.get('label'),total_tasks=len(tasks),final=len(final),scored=len(scored),unscored_final=len(final)-len(scored),
            pending=len(tasks)-len(final),scored_zero=sum(x==0 for x in scored),
            mean_over_scored=(sum(scored)/len(scored)) if scored else None,mean_over_scored_denominator=len(scored),
            mean_all_tasks_unscored_as_zero=(sum(scored)/len(tasks)) if len(final)==len(tasks) else None,
            aggregate_policy='raw_reward null when not scored; aggregate counts it as 0; full mean published only when all tasks are final',
            tokens_total=sum(r.get('total_tokens',0) for r in rows),model_calls=sum(r.get('model_calls_completed',0) for r in rows),
            cli_cost_estimate_usd=round(sum(r.get('cli_cost_estimate_usd',0) for r in rows),4),
            cost_note='Subscription run: cli_cost_estimate_usd is Claude Code\'s list-price estimate, not a charge.',rows=rows)
    tmp=out/'overview.tmp';tmp.write_text(json.dumps(ov,ensure_ascii=False,indent=1),encoding='utf-8');tmp.replace(out/'overview.json')
    fields=['task','status','run_status','raw_reward','reward_for_aggregate','terminal','exit_code','error','relay_error','wall_seconds','preparation_seconds',
            'has_answer_py','has_answer_FCStd','decisions_delivered','output_limit_continuations','model_requests_started','model_calls_completed','uncached_input_tokens','cache_creation_tokens','cache_read_tokens',
            'output_tokens','total_tokens','cli_cost_estimate_usd','models','trial_path']
    tmp=out/'report.tmp'
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
    tmp.replace(out/'report.csv')
    return rows

def preflight(out,exe):
    """No model call. Returns a dict of checks."""
    tasks=task_ids()
    leaks={t:[h for h in cr._HIDDEN if h in (DATASET/t/'instruction.md').read_text(encoding='utf-8')] for t in tasks}
    leaks={k:v for k,v in leaks.items() if v}
    st=cr.auth_status(exe) if exe else {}
    wsl=subprocess.run(['wsl','-d','Ubuntu','--',HARBOR,'--version'],capture_output=True,timeout=60).stdout.decode('utf-8','replace').strip()
    dk=subprocess.run(['wsl','-d','Ubuntu','--','docker','version','--format','{{.Server.Version}}'],capture_output=True,timeout=60)
    return dict(tasks=len(tasks),task_checks='PASS',instruction_hidden_marker_hits=leaks,cli=exe,cli_version=cli_version(exe) if exe else None,
                auth=st,subscription_ready=bool(exe and cr.subscription_ready(exe)),harbor=wsl,docker=dk.stdout.decode().strip() if dk.returncode==0 else None)

def keep_awake():
    """Ask Windows not to idle-sleep while this process runs (released on exit; changes no settings)."""
    if os.name=='nt':
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000|0x00000001)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--task',action='append',help='limit to these task IDs (pilot)')
    p.add_argument('--preflight-only',action='store_true')
    p.add_argument('--mock',action='store_true',help='zero-model plumbing test with tests/mock_claude.cmd; never a result')
    p.add_argument('--label',default='GeoTree Agent + Claude Code (subscription) Create-30')
    a=p.parse_args()
    if a.mock:os.environ['GEOTREE_CLAUDE_EXE']=str(ROOT/'tests'/'mock_claude.cmd');a.label='MOCK PLUMBING TEST - NOT A RESULT'
    exe=executable();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    pf=preflight(out,exe);(out/'preflight.json').write_text(json.dumps(pf,ensure_ascii=False,indent=1),encoding='utf-8')
    print('PREFLIGHT',json.dumps(pf,ensure_ascii=False),flush=True)
    if a.preflight_only:return
    if pf['instruction_hidden_marker_hits']:raise SystemExit('hidden-data marker appears in a public instruction; review cr._HIDDEN')
    if not pf['subscription_ready']:raise SystemExit('Claude Code subscription login not confirmed; stopping before any model call')
    if not a.mock and (cr.MODEL!='claude-opus-5-5' or cr.EFFORT!='max'):
        raise SystemExit(f'refusing: model/effort must be claude-opus-5-5/max, got {cr.MODEL}/{cr.EFFORT}')
    tasks=task_ids();queue=a.task or tasks
    if not set(queue)<=set(tasks):raise SystemExit('task outside Create-30')
    cfg=dict(label=a.label,mock=a.mock,provider='Claude Code CLI (claude -p), claude.ai subscription login',cli_version=pf['cli_version'],
             requested_model=cr.MODEL,effort=cr.EFFORT,agent='GeoTree studio.benchmark.claude_agent:ClaudeAgent (Enhanced, evidence-gated)',lean_env=cr.LEAN_ENV,lean_flags=cr.LEAN_FLAGS,
             dataset=str(DATASET),harbor=pf['harbor'],docker=pf['docker'],budget=BUDGET,frozen_sha256={f:sha(ROOT/f) for f in FROZEN})
    prev=jread(out/'run-config.json')
    if prev:
        drift=[k for k in ('mock','requested_model','effort','budget','frozen_sha256') if prev.get(k)!=cfg[k]]
        if drift:raise SystemExit('resume refused, configuration changed: '+','.join(drift))
    else:(out/'run-config.json').write_text(json.dumps(dict(cfg,created=now()),ensure_ascii=False,indent=1),encoding='utf-8')
    os.environ['GEOTREE_L_RUN_APPROVED']='EXPLICIT_PAIR_APPROVAL'
    report(out,tasks);log(out,'queue_start',tasks=queue)
    keep_awake()
    for task in queue:
        ts=trials(out,task)
        if ts:
            s=jread(ts[-1]/'summary.json')
            if s is None:raise SystemExit('interrupted trial needs inspection: '+str(ts[-1]))
            why=void_reason(ts[-1])
            if why is None:continue
            void=out/task/'_void';void.mkdir(exist_ok=True)
            if len(list(void.iterdir()))>=2:raise SystemExit('void limit reached for '+task+'; inspect')
            shutil.move(str(ts[-1]),str(void/ts[-1].name));log(out,'void',task=task,trial=ts[-1].name,reason=why)
        print('START',task,now(),flush=True);log(out,'start',task=task)
        row=execute(DATASET/task,'create',None,out,HARBOR,'claude',use_prior=False)
        rows={r['task']:r for r in report(out,tasks)}
        r=rows[task];log(out,'finish',task=task,status=r['status'],raw_reward=r['raw_reward'],error=r.get('error'),relay_error=r.get('relay_error'))
        print('FINISH',task,r['status'],r['raw_reward'],r.get('relay_error') or r.get('error') or '',flush=True)
        if (r.get('relay_error') or '').startswith('UsageLimit'):
            log(out,'stopped_usage_limit',task=task);print('STOP usage limit; rerun the same command after the limit resets',flush=True);raise SystemExit(75)
        if (r.get('relay_error') or '').startswith('PermissionError'):
            log(out,'stopped_login',task=task);raise SystemExit('Claude login lost; stopping')
        if r['status']!='SCORED' and void_reason(Path(r['trial_path'])):
            log(out,'stopped_infrastructure',task=task);raise SystemExit('Infrastructure failure before any model decision; inspect, then rerun to resume')
    log(out,'queue_finished');print('QUEUE_FINISHED',flush=True)
if __name__=='__main__':main()
