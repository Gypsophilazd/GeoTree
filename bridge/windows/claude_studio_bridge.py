"""Local Claude Code subscriber. Authentication remains with the unmodified CLI."""
import json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

URL=os.getenv('GEOTREE_STUDIO_URL','http://127.0.0.1:18765').rstrip('/')
ROOT=Path(os.getenv('GEOTREE_CLAUDE_EVIDENCE',str(Path.home()/'.geotree/claude-studio-relay')))
SCHEMA={'type':'object','additionalProperties':False,'required':['request_id','action','code','reason'],'properties':{k:{'type':'string'} for k in ('request_id','action','code','reason')}}
NO_WINDOW=getattr(subprocess,'CREATE_NO_WINDOW',0)
MODEL=os.getenv('GEOTREE_CLAUDE_MODEL','claude-opus-5-5')
EFFORT=os.getenv('GEOTREE_CLAUDE_EFFORT','max')
# Lean launch for the Claude provider. The official CAD Bench run uses CLAUDE_CODE_SIMPLE=1, which only
# accepts API keys; these switches approximate it while keeping the subscription login.
LEAN_ENV={'CLAUDE_CODE_MAX_OUTPUT_TOKENS':'128000','CLAUDE_CODE_DISABLE_ADVISOR_TOOL':'1',
          'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1','CLAUDE_CODE_DISABLE_CLAUDE_MDS':'1',
          'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','CLAUDE_CODE_DISABLE_BACKGROUND_TASKS':'1',
          'CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS':'1'}
LEAN_FLAGS=['--safe-mode','--disable-slash-commands']

def req(path,data=None):
    request=urllib.request.Request(URL+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=7) as response:return json.load(response)

def executable():
    configured=os.getenv('GEOTREE_CLAUDE_EXE')
    if configured and Path(configured).is_file():return configured
    found=shutil.which('claude')
    if found:return found
    candidates=[Path.home()/'.local/bin/claude.exe']
    local=os.getenv('LOCALAPPDATA')
    if local:candidates.extend((Path(local)/'Microsoft/WinGet/Packages').glob('Anthropic.ClaudeCode_*/claude.exe'))
    return next((str(p) for p in candidates if p.is_file()),None)

def subscription_ready(exe,env=None):
    env=env or os.environ
    forbidden=('ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN','ANTHROPIC_BASE_URL','CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_USE_VERTEX','CLAUDE_CODE_USE_FOUNDRY')
    if any(env.get(k) for k in forbidden):return False
    try:
        status=subprocess.run([exe,'auth','status'],capture_output=True,timeout=15,creationflags=NO_WINDOW,env=env)
        result=json.loads(status.stdout.decode('utf-8-sig'))
        return status.returncode==0 and result.get('authMethod')=='claude.ai'
    except (OSError,ValueError,subprocess.TimeoutExpired):return False

def parse_output(raw,job_id,allowed_actions=('run_freecad',)):
    result=json.loads(raw)
    if result.get('is_error'):raise ValueError('Claude Code reported an error')
    action=result.get('structured_output')
    if not isinstance(action,dict) or set(action)!=set(SCHEMA['required']):raise ValueError('Missing structured action')
    if any(not isinstance(v,str) for v in action.values()) or action['request_id']!=job_id or action['action'] not in allowed_actions:raise ValueError('Invalid action')
    models=result.get('modelUsage') or {}
    model=next(iter(models)) if len(models)==1 else 'Claude Code (model not reported)'
    return {'action':action,'usage':result.get('usage') or {},'model':model}

def argv_for(exe):
    return [exe,'-p','--output-format','json','--json-schema',json.dumps(SCHEMA,separators=(',',':')),
            '--model',MODEL,'--effort',EFFORT,'--tools','','--disallowedTools','mcp__*',
            '--strict-mcp-config','--setting-sources','','--no-session-persistence','--permission-prompts','none',*LEAN_FLAGS]

def run_job(exe,job):
    if not subscription_ready(exe):raise RuntimeError('Claude Code subscription login required')
    ROOT.mkdir(parents=True,exist_ok=True)
    folder=ROOT/job['id'];folder.mkdir(exist_ok=False);(folder/'minimal').mkdir()
    prompt=folder/'prompt.txt';prompt.write_text(job['prompt']+'\nGeoTree executes your complete script in its FreeCAD environment and collects /app/answer.FCStd; /app is the execution container, not your local working directory. If revision context includes an earlier script and error, use them to return the complete corrected script while preserving the original task.',encoding='utf-8')
    out=folder/'response.json';err=folder/'stderr.txt'
    argv=argv_for(exe)
    # The CLI inherits the user's own auth; no credential or API key is copied.
    with prompt.open('rb') as stdin,out.open('wb') as stdout,err.open('wb') as stderr:
        child=subprocess.Popen(argv,cwd=str(folder/'minimal'),stdin=stdin,stdout=stdout,stderr=stderr,creationflags=NO_WINDOW,env={**os.environ,**LEAN_ENV})
        end=time.monotonic()+600
        while child.poll() is None and time.monotonic()<end:
            try:
                if req('/api/jobs/'+job['id']).get('status')=='cancelled':child.terminate();child.wait(timeout=5);return None
            except (OSError,ValueError):pass
            time.sleep(1)
        if child.poll() is None:child.terminate();child.wait(timeout=5);raise TimeoutError('Claude Code timed out')
        if child.returncode:raise RuntimeError('Claude Code exited with code '+str(child.returncode))
    return parse_output(out.read_text(encoding='utf-8-sig'),job['id'])

def main():
    checked_at=0.0;ready=False;exe=None
    while True:
        if time.monotonic()-checked_at>=15:
            exe=executable()
            ready=bool(exe and subscription_ready(exe))
            checked_at=time.monotonic()
        try:req('/bridge/claude/heartbeat',{'ready':ready})
        except (OSError,ValueError):time.sleep(3);continue
        if not ready:time.sleep(15);continue
        try:job=req('/bridge/claude/claim',{})
        except (OSError,ValueError):time.sleep(3);continue
        if not job:time.sleep(2);continue
        try:
            result=run_job(exe,job)
            if result is not None:req('/bridge/claude/'+job['id']+'/result',result)
        except Exception as exc:
            try:req('/bridge/claude/'+job['id']+'/result',{'error':type(exc).__name__+': '+str(exc)[:200]})
            except (OSError,ValueError):pass
if __name__=='__main__':main()
