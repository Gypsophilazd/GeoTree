"""Claude Code subscription relay for GeoTree Harbor observations.

Claude is only the decision provider: it receives the public task plus GeoTree's
current observation and returns one action JSON. GeoTree (inside Harbor) keeps
validation, FreeCAD execution and feedback. The CLI runs with no tools, no MCP,
no settings files, in an empty folder, using the CLI's own stored claude.ai login.
No credential is read, copied or logged here.
"""
import json,os,re,subprocess,time
from pathlib import Path
from claude_studio_bridge import executable,parse_output,SCHEMA,NO_WINDOW,MODEL,EFFORT,LEAN_ENV,LEAN_FLAGS

ROLE=Path(__file__).with_name('claude-cad-role.md')  # Claude-only; cad-role.md stays with the Codex relay
# Variables that could redirect billing/auth away from the CLI's own subscription login,
# plus the hosting desktop session's private variables.
_DROP_PREFIX=('ANTHROPIC_','CLAUDE_CODE_','CLAUDE_AGENT_SDK','AWS_BEARER_TOKEN_BEDROCK')
_DROP_EXACT=('CLAUDECODE','CLAUDE_PID','DEEPSEEK_API_KEY','OPENAI_API_KEY')
_LIMIT=re.compile(r'usage limit|limit reached|rate.?limit|out of (extra )?usage|credit balance|quota',re.I)
_HIDDEN=('reference.FCStd','spec.json','param_check','/tests/grader','/solution/','verifier_result')

class UsageLimit(RuntimeError):pass

def clean_env(base=None):
    base=dict(os.environ if base is None else base)
    return {k:v for k,v in base.items() if not k.startswith(_DROP_PREFIX) and k not in _DROP_EXACT}

def auth_status(exe,env=None):
    """Return only non-secret auth fields of the CLI's own login."""
    r=subprocess.run([exe,'auth','status'],capture_output=True,timeout=30,creationflags=NO_WINDOW,env=env or clean_env())
    try:d=json.loads(r.stdout.decode('utf-8-sig'))
    except ValueError:d={}
    keep=('loggedIn','authMethod','apiProvider','subscriptionType','apiKeySource','loginExpiresAt')
    return {'returncode':r.returncode,**{k:d.get(k) for k in keep if k in d}}

def subscription_ready(exe,env=None):
    s=auth_status(exe,env)
    return s.get('returncode')==0 and s.get('loggedIn') is True and s.get('authMethod')=='claude.ai' and s.get('apiProvider') in (None,'firstParty') and not s.get('apiKeySource')

def argv_for(exe,debug_file=None):
    argv=[exe,'-p','--output-format','stream-json','--verbose','--json-schema',json.dumps(SCHEMA,separators=(',',':')),
          '--model',MODEL,'--effort',EFFORT,'--tools','','--disallowedTools','mcp__*','--strict-mcp-config',
          '--setting-sources','','--no-session-persistence','--permission-prompts','none',*LEAN_FLAGS,
          '--system-prompt',ROLE.read_text(encoding='utf-8').strip()]  # replaces Claude Code's default prompt
    if debug_file:argv+=['--debug-file',str(debug_file)]
    return argv

def model_env():return {**clean_env(),**LEAN_ENV}

_REDACT=[re.compile(p,re.I) for p in (r'(bearer\s+)\S+',r'sk-ant-[\w-]+',r'((?:authorization|x-api-key|cookie|set-cookie|api[_-]?key|access[_-]?token|refresh[_-]?token|oauth[_-]?token|password|secret)["\']?\s*[:=]\s*)("[^"]*"|\'[^\']*\'|[^\s,}]+)',r'\b[A-Za-z0-9_\-]{40,}\b')]
def redact(line):
    for i,p in enumerate(_REDACT):
        line=p.sub((lambda m:(m.group(1) if m.lastindex else '')+'[REDACTED]'),line)
    return line
def effort_evidence(debug_file,out):
    """Keep redacted lines mentioning effort/thinking/model, then delete the raw debug log."""
    p=Path(debug_file)
    try:
        lines=[redact(l.strip())[:600] for l in p.read_text(encoding='utf-8',errors='replace').splitlines()
               if re.search(r'effort|thinking|model',l,re.I)]
        Path(out).write_text('\n'.join(lines[:300]),encoding='utf-8')
    finally:
        p.unlink(missing_ok=True)

def run_streaming(argv,prompt,cwd,env,timeout,events_path,progress_path):
    """Run the CLI with stream-json, log every event as it arrives, fail fast on a model mismatch.
    Returns (returncode, result_event or {}, stderr_bytes, init_event or {})."""
    import threading
    state={'init':{},'result':{},'events':0,'last':time.time(),'mismatch':None}
    proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=cwd,env=env,creationflags=NO_WINDOW)
    err=[]
    def pump_err():err.append(proc.stderr.read())
    def pump_out():
        with open(events_path,'wb') as f:
            for raw in proc.stdout:
                f.write(raw);f.flush();state['events']+=1;state['last']=time.time()
                try:ev=json.loads(raw)
                except ValueError:continue
                if ev.get('type')=='system' and ev.get('subtype')=='init':
                    state['init']=ev
                    m=str(ev.get('model') or '')
                    if not m.startswith(MODEL):state['mismatch']=m;proc.kill()
                elif ev.get('type')=='result':state['result']=ev
    te=threading.Thread(target=pump_err,daemon=True);to=threading.Thread(target=pump_out,daemon=True);te.start();to.start()
    proc.stdin.write(prompt);proc.stdin.close()
    start=time.time();end=start+timeout
    try:
        while proc.poll() is None:
            if time.time()>=end:proc.kill();proc.wait(10);raise subprocess.TimeoutExpired(argv,timeout)
            _w(progress_path,{'elapsed_s':round(time.time()-start,1),'events':state['events'],'since_last_event_s':round(time.time()-state['last'],1),'init_model':state['init'].get('model')})
            time.sleep(5)
    finally:
        to.join(15);te.join(5)
        _w(progress_path,{'elapsed_s':round(time.time()-start,1),'events':state['events'],'since_last_event_s':round(time.time()-state['last'],1),'init_model':state['init'].get('model'),'finished':True})
    if state['mismatch'] is not None:raise RuntimeError('requested_model_not_used:init='+state['mismatch'])
    return proc.returncode,state['result'],(err[0] if err else b''),state['init']

def prompt_for(obs):
    # Claude-specific guidance; execution and validation remain in the shared runtime.
    visible={k:v for k,v in obs.items() if k!='remaining_steps'}  # internal validator field, not a real limit
    first=('There is no successful model yet: reply with run_freecad and a complete script.' if not obs.get('history')
           else 'Inspect history and last_cad_script. Either send a complete corrected script, or done if the artifact exists and nothing needs correcting.')
    return ('Decide the next GeoTree action for this observation. '+first+' The observation JSON follows.\n'+json.dumps(visible,separators=(',',':'),ensure_ascii=False))

def normalize_usage(u):
    """GeoTree's soft budget counts input+output. Count cached input too, as the Codex runs did."""
    u=u or {}
    raw_in=int(u.get('input_tokens') or 0);cw=int(u.get('cache_creation_input_tokens') or 0);cr=int(u.get('cache_read_input_tokens') or 0)
    return {'input_tokens':raw_in+cw+cr,'output_tokens':int(u.get('output_tokens') or 0),
            'input_tokens_details':{'cached_tokens':cr,'cache_creation_tokens':cw,'uncached_tokens':raw_in}}

def _w(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')

def relay(trial,local,end,mailbox,alive=None):
    exe=executable();env=model_env()
    local=Path(local);local.mkdir(parents=True,exist_ok=False)
    workspace=local/'minimal';workspace.mkdir();mailbox=Path(mailbox)
    status=auth_status(exe,env) if exe else {}
    _w(local/'auth-status.json',status)
    if not exe or not subscription_ready(exe,env):raise PermissionError('Claude Code subscription login required')
    _w(local/'provider.json',{'provider':'claude-code-cli','cli':exe,'requested_model':MODEL,'effort':EFFORT,'retries':0,'tools':'none','lean_env':LEAN_ENV,'lean_flags':LEAN_FLAGS})
    try:
        i=-1
        while True:
            i+=1
            request=mailbox/f'observation-{i}.json'
            while not request.is_file():
                if (mailbox/'terminal.json').exists():return
                if alive is not None and not alive():return
                if time.time()>=end:raise TimeoutError('trial_deadline')
                time.sleep(.5)
            raw=request.read_bytes();packet=json.loads(raw);obs=packet['observation'];deadline=min(end,packet['deadline'])
            (local/f'observation-{i}.json').write_bytes(raw)
            prompt=prompt_for(obs)
            leaked=[h for h in _HIDDEN if h in prompt]
            if leaked:raise RuntimeError('hidden_data_in_prompt:'+','.join(leaked))
            (local/f'request-{i}.txt').write_text(prompt,encoding='utf-8')
            started=time.time();_w(local/f'request-started-{i}.json',{'model':MODEL,'effort':EFFORT,'time':started})
            dbg=(workspace.parent/f'debug-{i}.tmp') if os.getenv('GEOTREE_CLAUDE_EFFORT_PROBE')=='1' and i==0 else None
            try:
                rc,meta,stderr,init=run_streaming(argv_for(exe,dbg),prompt.encode('utf-8'),str(workspace),env,max(1,deadline-time.time()-2),
                                                  local/f'events-{i}.jsonl',local/f'progress-{i}.json')
            except subprocess.TimeoutExpired as exc:
                # The trial's time is up. Stay quiet so GeoTree ends normally and the verifier scores any artifact.
                _w(local/f'exit-{i}.json',{'returncode':None,'timeout':True,'seconds':round(time.time()-started,3)})
                _w(local/'relay-timeout.json',{'error':'trial_time_limit','turn':i});return
            finally:
                if dbg is not None and dbg.exists():effort_evidence(dbg,local/f'effort-evidence-{i}.txt')
            (local/f'stderr-{i}.txt').write_bytes(stderr)
            if init:_w(local/f'init-{i}.json',{k:init.get(k) for k in ('model','apiKeySource','permissionMode','tools','mcp_servers','claude_code_version','output_style','effort','thinking')})
            if init.get('apiKeySource') not in (None,'none'):raise PermissionError('api_key_source_in_use:'+str(init.get('apiKeySource')))
            _w(local/f'exit-{i}.json',{'returncode':rc,'seconds':round(time.time()-started,3)})
            text=json.dumps(meta)
            if meta:
                _w(local/f'telemetry-{i}.json',{k:meta.get(k) for k in ('is_error','subtype','num_turns','duration_ms','duration_api_ms','total_cost_usd','usage','modelUsage','api_error_status','stop_reason')})
            message=' '.join(str(meta.get(k) or '') for k in ('result','subtype','api_error_status'))+' '+stderr.decode('utf-8','replace')[-2000:]
            if (rc or meta.get('is_error')) and (meta.get('api_error_status')==429 or _LIMIT.search(message)):
                raise UsageLimit('claude_usage_limit')
            if rc:raise RuntimeError('Claude Code exited with code '+str(rc))
            err=stderr.decode('utf-8','replace')
            if re.search(r'Unknown --effort|Unknown --model|ignoring it',err):raise RuntimeError('cli_ignored_model_or_effort')
            mu=meta.get('modelUsage') or {}
            main=mu.get(MODEL) or next((v for k,v in mu.items() if k.startswith(MODEL)),None)
            if not main or not (main.get('outputTokens') or 0):raise RuntimeError('requested_model_not_used:'+','.join(mu))
            result=parse_output(text,obs['request_id'],tuple(obs.get('allowed_actions') or ('run_freecad','done')))
            usage=normalize_usage(result['usage'])
            _w(local/f'usage-{i}.json',{'usage':usage,'raw_usage':result['usage'],'model':result['model'],'modelUsage':meta.get('modelUsage'),'total_cost_usd_cli_estimate':meta.get('total_cost_usd')})
            if (mailbox/'terminal.json').exists():return
            _w(local/f'action-{i}.json',{'action':result['action'],'usage':usage})
            temp=mailbox/f'action-{i}.tmp';temp.write_text(json.dumps({'action':result['action'],'usage':usage}),encoding='utf-8');temp.replace(mailbox/f'action-{i}.json')
    except Exception as e:
        _w(local/'relay-error.json',{'error':type(e).__name__,'detail':str(e)[:500]})
        raise
