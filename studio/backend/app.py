import csv,json,os,uuid,ast,time,threading,subprocess,sys,re
import tomllib
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse
from pydantic import BaseModel
from .core import ROOT,cad,sha,validate,preview_existing
from . import deepseek, codex_api, model_calls
from geotree.ambiguity import clarify as clarify_ambiguity, digest, instruction_for_build, perturb
app=FastAPI(); DATA=Path(os.getenv('GEOTREE_STUDIO_RUN_DIR',str(ROOT/'.geotree/studio/jobs'))).resolve();DATA.mkdir(parents=True,exist_ok=True);FRONT=ROOT/'studio/frontend'
lock=threading.RLock()
claude_bridge={'ready':False,'last_seen':0.0}
@app.middleware('http')
async def same_origin(request,call_next):
 origin=request.headers.get('origin')
 if request.method=='POST' and origin and origin not in ('http://127.0.0.1:18765','http://localhost:18765','http://127.0.0.1:8765','http://localhost:8765','http://127.0.0.1:18961','http://localhost:18961','http://127.0.0.1:18962','http://localhost:18962','http://127.0.0.1:18963','http://localhost:18963','http://127.0.0.1:18964','http://localhost:18964','http://127.0.0.1:18965','http://localhost:18965'):
  return JSONResponse({'detail':'cross-origin write disallowed'},status_code=403)
 return await call_next(request)

def jd(i):
 if not re.fullmatch('[a-f0-9]{32}',i) or not (DATA/i).is_dir():raise HTTPException(404)
 return DATA/i
def read(p):return json.loads((p/'state.json').read_text())
def save(p,s):
 tmp=p/'tmp.json';tmp.write_text(json.dumps(s,ensure_ascii=False));tmp.replace(p/'state.json')
def append_event(p,event,status,data):
 with (p/'events.jsonl').open('a') as stream:
  stream.write(json.dumps(dict(time=time.time(),event=event,status=status,data=data),default=str,ensure_ascii=False)+'\n')
def update(p,status=None,event=None,**kw):
 with lock:
  s=read(p)
  if s['status']=='cancelled' and status!='cancelled':return s
  if status:s['status']=status
  s.update(kw)
  if event:append_event(p,event,s['status'],kw)
  save(p,s);return s
PROMPT='Return a JSON CAD action with exact request_id, action=run_freecad, code, reason. No tools. Build a valid single parametric PartDesign Body using distinct named features. Only import FreeCAD, Part, Sketcher, math. No functions, classes, reflection, files or OS; loops allowed. For FreeCAD 1.1 avoid Sketcher SketchObject.Support; use explicit Placement for sketches. The validator rejects slash characters in string literals except the save path: in FreeCAD expression strings replace division by 2 with multiplication by 0.5. Python arithmetic division outside strings is fine. Save only doc.saveAs("/app/answer.FCStd"). For under-specified obvious dimensions choose and state reasonable assumptions. '
SCRIPT_HINT='The validator also rejects try, with, lambda, def, class and "from x import y" statements; write straight code and loops only. '
DIRECT_BUILD_HINT='The user chose to build now. Follow the original description and answers; choose reasonable values for unspecified dimensions and shapes and state assumptions in the reason. '
def get_prompt(s):return PROMPT+(SCRIPT_HINT if s.get('source_task') else '')+(DIRECT_BUILD_HINT if s.get('clarification_mode')=='assume_missing' else '')+json.dumps(dict(request_id=s['id'],public_task=s['prompt'],revision=s.get('revision')),ensure_ascii=False)
def execute(p,a,usage,model):
 try:
  if isinstance(a,dict) and isinstance(a.get('code'),str) and len(a['code'])<=24000:
   (p/'answer.py').write_text(a['code'],encoding='utf-8')
  validate(a,p.name)
  if a['action']!='run_freecad':raise ValueError('expected run_freecad')
  update(p,'building','validated_action',reason=a['reason'],usage=usage,model=model)
  if read(p)['status']=='cancelled':return
  m=cad(p,a['code']);update(p,'replaying','features_exported',features=m,sha=m['artifact_sha256'])
  if read(p)['status']=='cancelled':return
  r=cad(p,a['code'],'replay',True)
  same=len(m['steps'])==len(r['steps']) and all((x['name'],x['type'],x['solids'])==(y['name'],y['type'],y['solids']) and abs(x['volume']-y['volume'])<1e-5 and max(abs(a-b) for a,b in zip(x['bounds'],y['bounds']))<1e-5 for x,y in zip(m['steps'],r['steps']))
  update(p,'done' if same else 'failed','independent_freecadcmd_replay',replay='FEATURE_AND_METRIC_MATCH' if same else 'MISMATCH')
 except Exception as e:
  message=str(e)
  if message=='name not allowed' and isinstance(a,dict) and isinstance(a.get('code'),str):
   try:
    denied={'open','exec','eval','compile','getattr','setattr','delattr','globals','locals','vars','input','help','breakpoint','type','object','super','memoryview','__import__'}
    names=sorted({n.id for n in ast.walk(ast.parse(a['code'])) if isinstance(n,ast.Name) and (n.id in denied or n.id.startswith('_'))})
    if names:message+=': '+', '.join(names[:8])
   except (SyntaxError,ValueError):pass
  update(p,'failed','runtime_error',error=message)
@app.get('/')
def index():return FileResponse(FRONT/'index.html')
@app.get('/repair/{phase}.png')
def repair_image(phase:str):
 if phase not in ('before','after'):raise HTTPException(404)
 return FileResponse(FRONT/'repair'/f'{phase}.png',media_type='image/png')
@app.get('/api/providers')
def providers():
 claude_ready=claude_bridge['ready'] and time.monotonic()-claude_bridge['last_seen']<45
 return {'Codex':'LIVE · requires Windows bridge','Codex API Key':'LIVE · gpt-6.2-sol/high' if codex_api.configured() else 'NOT_CONFIGURED · 配置 Codex API key','Claude':'LIVE · 本机已登录' if claude_ready else 'NOT_CONFIGURED · 请登录 Claude Code 并启动中继','DeepSeek Flash':'LIVE' if deepseek.available() else 'NOT_CONFIGURED','Mock':'MOCK · transport only'}
@app.get('/api/health')
def health():return {'service':'GeoTree Studio','root':str(ROOT.resolve()),'data':str(DATA)}
class ApiKey(BaseModel):
 key:str
 base_url:str|None=None
@app.post('/api/deepseek/key')
def configure_deepseek(x:ApiKey,request:Request):
 origin=request.headers.get('origin','')
 host=request.headers.get('host','')
 if host not in ('127.0.0.1:18962','localhost:18962','127.0.0.1:18963','localhost:18963','127.0.0.1:18964','localhost:18964','127.0.0.1:18965','localhost:18965') or origin!='http://'+host:
  raise HTTPException(403,'仅允许本机页面配置密钥')
 try:deepseek.save_key(x.key)
 except ValueError as e:raise HTTPException(400,str(e))
 except OSError:raise HTTPException(500,'无法保存本机密钥')
 return {'configured':True}
@app.post('/api/codex/key')
def configure_codex_key(x:ApiKey,request:Request):
 origin=request.headers.get('origin','')
 host=request.headers.get('host','')
 if not host.startswith(('127.0.0.1:','localhost:')) or not origin.startswith('http://'+host):
  raise HTTPException(403,'仅允许本机页面配置密钥')
 try:codex_api.save_key(x.key,x.base_url)
 except ValueError as e:raise HTTPException(400,str(e))
 except OSError:raise HTTPException(500,'无法保存本机 Codex API key')
 return {'configured':True,'model':codex_api.MODEL,'effort':codex_api.EFFORT,'base_url':codex_api._base_url()}

class AmbiguityInput(BaseModel):
 task:str
 provider:str='Codex'
 perturb:bool=True
 kind:str='underspec'
 count:int=1
 clarify:bool=False
 simulate_user:bool=True
 max_rounds:int|None=None
 batch:bool=False

def _create30_task(task):
 if not re.fullmatch(r'freecad-[0-9a-f]{10,11}',task):raise HTTPException(400,'invalid Create-30 task')
 path=ROOT.parent/'CAD-Bench-V3-Dataset'/'cad-bench'/task/'instruction.md'
 if not path.is_file():raise HTTPException(404,'Create-30 public instruction not found')
 original=path.read_text(encoding='utf-8').strip()
 return path,original

@app.get('/api/ambiguity/tasks')
def ambiguity_tasks():
 dataset=ROOT.parent/'CAD-Bench-V3-Dataset'/'cad-bench'
 rows=[]
 for path in sorted(dataset.glob('freecad-*/instruction.md')):
  task=path.parent.name
  toml=path.parent/'task.toml'
  if toml.is_file() and tomllib.loads(toml.read_text(encoding='utf-8')).get('metadata',{}).get('gnucleus_source_date')=='v3-bench-create':
   rows.append({'task':task,'original_sha256':digest(path.read_text(encoding='utf-8').strip())})
 return {'count':len(rows),'tasks':rows}

BATCH=ROOT/'.geotree'/'ambiguity_create30_20261208'

def _frozen_perturbation(task,original):
 path=BATCH/'private'/task/'perturbation.json'
 if not path.is_file():raise HTTPException(404,'这道题还没有冻结的扰动版本')
 saved=json.loads(path.read_text(encoding='utf-8'))
 if saved.get('original_sha256')!=digest(original) or saved.get('perturbed_sha256')!=digest(saved.get('perturbed','')):raise HTTPException(409,'冻结的扰动题与原题不匹配')
 return saved

@app.post('/api/ambiguity/prepare')
def prepare_ambiguity(x:AmbiguityInput):
 if x.provider not in ('DeepSeek Flash','Claude','Codex','Codex API Key'):raise HTTPException(400,'选择 DeepSeek、Claude、Codex 订阅或 Codex API Key')
 if x.perturb and x.kind not in ('underspec','conflict','fuzzy'):raise HTTPException(400,'invalid perturbation type')
 if (x.perturb and not 1<=x.count<=3) or (x.max_rounds is not None and x.max_rounds<1):raise HTTPException(400,'invalid ambiguity settings')
 path,original=_create30_task(x.task)
 root=DATA.parent/'ambiguity'; private=root/x.task;private.mkdir(parents=True,exist_ok=True)
 original_file=private/'original-instruction.md'
 if not original_file.exists():
  original_file.write_text(original,encoding='utf-8')
  if os.name!='nt':original_file.chmod(0o600)
 if original_file.read_text(encoding='utf-8')!=original:raise HTTPException(409,'原题已变化，拒绝覆盖')
 usage=[]
 def model(stage,prompt):
  response,tokens,model_name=model_calls.call(x.provider,stage,prompt)
  usage.append({'stage':stage,'model':model_name,'usage':tokens})
  return response
 try:
  if x.batch:result=_frozen_perturbation(x.task,original)
  elif x.perturb:result=perturb(original,model,x.kind,x.count)
  else:result={'original_sha256':digest(original),'perturbed':original,'perturbed_sha256':digest(original),'kind':'original','count':0,'edits':[],'review_status':'original'}
  result.update(task=x.task,provider=x.provider,original_instruction_path=str(original_file),original_sha256=digest(original))
  (private/'perturbation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
  if os.name!='nt':(private/'perturbation.json').chmod(0o600)
  if x.perturb or x.batch:
   (private/'perturbed-instruction.md').write_text(result['perturbed'],encoding='utf-8')
   if os.name!='nt':(private/'perturbed-instruction.md').chmod(0o600)
  if x.clarify:
   clarification=clarify_ambiguity(result['perturbed'],original,model,x.max_rounds,x.simulate_user) if x.simulate_user else clarify_ambiguity(result['perturbed'],original,model,x.max_rounds,False)
   clarification.update(task=x.task,perturbed_sha256=result['perturbed_sha256'],provider=x.provider,simulate_user=x.simulate_user,max_rounds=x.max_rounds)
   (private/'clarification.json').write_text(json.dumps(clarification,ensure_ascii=False,indent=2),encoding='utf-8')
   if os.name!='nt':(private/'clarification.json').chmod(0o600)
   result['clarification']=clarification
  (private/'usage.json').write_text(json.dumps(usage,ensure_ascii=False,indent=2),encoding='utf-8')
  if os.name!='nt':(private/'usage.json').chmod(0o600)
  instruction=result['perturbed']
  if result.get('clarification',{}).get('status')=='ready':instruction=instruction_for_build(result['clarification'])
  can_build=not x.clarify or result.get('clarification',{}).get('status')=='ready'
  return {'task':x.task,'original_sha256':result['original_sha256'],'perturbed_sha256':result['perturbed_sha256'],
          'original':original,'perturbed':result['perturbed'],'clarification':result.get('clarification'),
          'instruction':instruction,'can_build':can_build,'usage':usage,
          'saved_dir':str(private)}
 except Exception as exc:
  (private/'model-error.json').write_text(json.dumps({'task':x.task,'provider':x.provider,
      'model':model_calls.MODEL,'effort':model_calls.EFFORT,'error_type':type(exc).__name__,
      'message':str(exc)[:800],'usage':usage},ensure_ascii=False,indent=2),encoding='utf-8')
  if os.name!='nt':(private/'model-error.json').chmod(0o600)
  raise HTTPException(502,type(exc).__name__+': '+str(exc)[:500])

class AmbiguityAnswer(BaseModel):
 answer:str
 perturbed_sha256:str

class ClarificationStart(BaseModel):
 prompt:str
 provider:str

class ClarificationAnswer(BaseModel):
 answer:str

@app.post('/api/clarification/{session_id}/build-now')
def clarification_build_now(session_id:str,x:ClarificationAnswer):
 path=_clarification_file(session_id)
 with lock:
  state=json.loads(path.read_text(encoding='utf-8'))
  if state.get('status')!='awaiting_user':raise HTTPException(409,'当前没有待回答的澄清问题')
  questions=state.get('unanswered_questions',[])
  answers=x.answer.splitlines()
  if len(answers)>len(questions):raise HTTPException(400,'回答行数超过问题数量')
  if state.get('pending_answers'):
   del state['history'][-len(state['pending_answers']):]
   state.pop('pending_answers',None)
  for question,answer in zip(questions,answers):
   if answer.strip():state['history'].append({'question':question,'answer':answer.strip()})
  state['status']='build_now'
  state['build_mode']='assume_missing'
  state['instruction']=instruction_for_build(state)
  path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
  if os.name!='nt':path.chmod(0o600)
  return {'id':session_id,'instruction':state['instruction'],'provider':state['provider'],'clarification':state}

def _clarification_file(session_id):
 if not re.fullmatch('[a-f0-9]{32}',session_id):raise HTTPException(404)
 path=DATA.parent/'clarification'/f'{session_id}.json'
 if not path.is_file():raise HTTPException(404)
 return path

def _clarification_step(path,state):
 usage=[]
 def model(stage,prompt):
  response,tokens,name=model_calls.call(state['provider'],stage,prompt)
  usage.append({'stage':stage,'model':name,'usage':tokens})
  return response
 try:
  result=clarify_ambiguity(state['prompt'],state['prompt'],model,max_rounds=None,simulate_user=False,
                           initial_history=state.get('history',[]),start_round=state.get('rounds',0),prioritize_overall=True)
 except Exception as exc:
  raise HTTPException(502,'澄清失败：'+str(exc)[:300])
 state.pop('pending_answers',None)
 state.update(result,usage=state.get('usage',[])+usage)
 path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
 if os.name!='nt':path.chmod(0o600)
 return {'id':path.stem,'clarification':result,'can_build':result['status']=='ready',
         'instruction':instruction_for_build(result) if result['status']=='ready' else None}

@app.post('/api/clarification/start')
def clarification_start(x:ClarificationStart):
 if not 1<=len(x.prompt.strip())<=6000 or x.provider not in ('Codex','Codex API Key','Claude','DeepSeek Flash'):
  raise HTTPException(400,'请输入建模描述并选择支持澄清的模型提供方')
 root=DATA.parent/'clarification';root.mkdir(parents=True,exist_ok=True)
 path=root/(uuid.uuid4().hex+'.json')
 return _clarification_step(path,{'prompt':x.prompt.strip(),'provider':x.provider,'history':[],'rounds':0})

@app.post('/api/clarification/{session_id}/answer')
def clarification_answer(session_id:str,x:ClarificationAnswer):
 path=_clarification_file(session_id)
 with lock:
  state=json.loads(path.read_text(encoding='utf-8'))
  questions=state.get('unanswered_questions',[])
  answers=[line.strip() for line in x.answer.splitlines() if line.strip()]
  if state.get('status')!='awaiting_user' or len(answers)!=len(questions):raise HTTPException(400,'请按顺序每题填写一行回答')
  if any(re.fullmatch(r'(?:不知道|不清楚|不确定|未确定|没有|暂时不知道|无|待定)[。！!？?]?',a) for a in answers):
   raise HTTPException(400,'关键参数尚未确定，请补充后继续澄清')
  if state.get('pending_answers'):
   del state['history'][-len(state['pending_answers']):]
  state['pending_answers']=[{'question':q,'answer':a} for q,a in zip(questions,answers)]
  state['history'] += state['pending_answers']
  path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
  return _clarification_step(path,state)
@app.post('/api/ambiguity/{task}/answer')
def ambiguity_answer(task:str,x:AmbiguityAnswer,request:Request):
 _,original=_create30_task(task)
 private=DATA.parent/'ambiguity'/task
 perturbation=json.loads((private/'perturbation.json').read_text(encoding='utf-8'))
 if perturbation.get('perturbed_sha256')!=x.perturbed_sha256 or perturbation.get('original_sha256')!=digest(original):raise HTTPException(409,'原题或扰动题已变化')
 path=private/'clarification.json'
 if not path.is_file():raise HTTPException(409,'没有待回答的澄清问题')
 result=json.loads(path.read_text(encoding='utf-8'))
 questions=result.get('unanswered_questions',[])
 answers=[line.strip() for line in x.answer.splitlines() if line.strip()]
 if result.get('status')!='awaiting_user' or len(answers)!=len(questions):raise HTTPException(400,'请按顺序每题填写一行回答')
 history=result.get('history',[])+[{'question':q,'answer':a} for q,a in zip(questions,answers)]
 perturbation=json.loads((private/'perturbation.json').read_text(encoding='utf-8'))
 provider=perturbation['provider']
 usage=json.loads((private/'usage.json').read_text(encoding='utf-8'))
 def model(stage,prompt):
  response,tokens,model_name=model_calls.call(provider,stage,prompt)
  usage.append({'stage':stage,'model':model_name,'usage':tokens})
  return response
 try:
  next_round=clarify_ambiguity(perturbation['perturbed'],original,model,result.get('max_rounds'),False,history,result.get('rounds',0))
 except Exception as exc:raise HTTPException(502,type(exc).__name__+': '+str(exc)[:400])
 next_round.update(task=task,perturbed_sha256=x.perturbed_sha256,provider=provider,simulate_user=False,max_rounds=result.get('max_rounds'),review_status='user_answered')
 path.write_text(json.dumps(next_round,ensure_ascii=False,indent=2),encoding='utf-8')
 (private/'usage.json').write_text(json.dumps(usage,ensure_ascii=False,indent=2),encoding='utf-8')
 instruction=instruction_for_build(next_round) if next_round['status']=='ready' else None
 return {'task':task,'original':original,'perturbed':perturbation['perturbed'],'perturbed_sha256':x.perturbed_sha256,
         'provider':provider,'instruction':instruction,'can_build':next_round['status']=='ready',
         'clarification':next_round,'usage':usage}
@app.get('/api/jobs')
def jobs():return sorted([read(p) for p in DATA.iterdir() if (p/'state.json').is_file()],key=lambda s:s['created'],reverse=True)
class Input(BaseModel):
 prompt:str
 provider:str
 source_task:str|None=None
 perturbation_sha256:str|None=None
 clarification_id:str|None=None
@app.post('/api/jobs')
def create(x:Input):
 return create_run(x)

def create_run(x,revision=None):
 if not 1<=len(x.prompt.strip())<=24000 or x.provider not in providers():raise HTTPException(400)
 with lock:
  if x.provider=='Codex' and len([s for s in jobs() if s['provider']=='Codex'])>=int(os.getenv('GEOTREE_STUDIO_CODEX_LIMIT','100')):raise HTTPException(409,'Codex session authorization limit for this run directory')
  if any(s['status'] in ('queued','model','building','replaying') for s in jobs()):raise HTTPException(409,'Only one active run')
  if x.provider=='DeepSeek Flash' and not deepseek.available():raise HTTPException(409,'NOT_CONFIGURED')
  if x.provider=='Codex API Key' and not codex_api.configured():raise HTTPException(409,'NOT_CONFIGURED')
  if x.provider=='Claude' and not (claude_bridge['ready'] and time.monotonic()-claude_bridge['last_seen']<45):raise HTTPException(409,'Claude Code 未登录或本机中继未连接')
  p=DATA/uuid.uuid4().hex;p.mkdir()
  s=dict(id=p.name,prompt=x.prompt,provider=x.provider,mode='MOCK' if x.provider=='Mock' else 'LIVE',created=time.time(),status='queued');
  if x.clarification_id:
   clarification=json.loads(_clarification_file(x.clarification_id).read_text(encoding='utf-8'))
   if clarification.get('provider')!=x.provider or clarification.get('status') not in ('ready','build_now'):
    raise HTTPException(409,'澄清记录状态已变化')
   expected=clarification.get('instruction') if clarification['status']=='build_now' else instruction_for_build(clarification)
   if x.prompt!=expected:raise HTTPException(409,'建模描述与澄清记录不一致')
   s.update(clarification_id=x.clarification_id,clarification_mode=clarification.get('build_mode','complete'))
  if x.source_task:
   if not re.fullmatch(r'freecad-[0-9a-f]{10,11}',x.source_task) or not x.perturbation_sha256:raise HTTPException(400,'invalid perturbation binding')
   ambiguity=DATA.parent/'ambiguity'/x.source_task/'perturbation.json'
   if not ambiguity.is_file():raise HTTPException(409,'perturbed task not found')
   saved=json.loads(ambiguity.read_text(encoding='utf-8'))
   if saved.get('perturbed_sha256')!=x.perturbation_sha256:raise HTTPException(409,'perturbation changed since review')
   accepted={saved.get('perturbed')}
   clarification_file=ambiguity.parent/'clarification.json'
   if clarification_file.is_file():
    clarification=json.loads(clarification_file.read_text(encoding='utf-8'))
    if clarification.get('status')=='ready' and clarification.get('perturbed_sha256')==x.perturbation_sha256:
     accepted.add(instruction_for_build(clarification))
   if x.prompt not in accepted:raise HTTPException(409,'建模描述与已审核的扰动/澄清记录不匹配')
   s.update(source_task=x.source_task,perturbation_sha256=x.perturbation_sha256,original_sha256=saved.get('original_sha256'),ambiguity_mode='clarified' if x.prompt!=saved.get('perturbed') else saved.get('kind'))
  if revision:s['revision']=revision
  save(p,s)
 update(p,event='user_text_received')
 if x.provider=='Mock':update(p,'done','mock_transport_only',note='No CAD or benchmark produced.')
 if x.provider=='Codex API Key':
  def go_api():
   try:
    update(p,'model','codex_api_started',model=codex_api.MODEL+'/'+codex_api.EFFORT)
    prompt=get_prompt(s)
    for attempt in range(1,4):
     if read(p)['status']=='cancelled':return
     action,usage,model=codex_api.call(prompt)
     execute(p,action,usage,model)
     current=read(p)
     if current['status']!='failed' or attempt==3:return
     previous_code=action.get('code','') if isinstance(action,dict) else ''
     update(p,'model','codex_api_retry',attempt=attempt+1,error=None,features=None,sha=None,replay=None)
     prompt=get_prompt(s)+'\nRepair the previous script using this execution error. Return a complete corrected script. '+json.dumps({'previous_code':previous_code,'error':current.get('error')},ensure_ascii=False)
   except Exception as e:update(p,'failed','codex_api_failed',error=str(e))
  threading.Thread(target=go_api,daemon=True).start()
 if x.provider=='DeepSeek Flash':
  def go():
   try:
    update(p,'model','provider_started')
    last_event=0.0
    def emit(event,stream):
     nonlocal last_event
     now=time.monotonic()
     if now-last_event>=0.5:
      with lock:
       state=read(p)
       if state['status']=='model':append_event(p,event,'model',{'stream':stream})
      last_event=now
    prompt=get_prompt(s)
    for attempt in range(1,4):
     if read(p)['status']=='cancelled':return
     a,u,m=deepseek.call(prompt,emit)
     if read(p)['status']=='cancelled':return
     execute(p,a,u,m)
     current=read(p)
     if current['status']!='failed' or attempt==3:return
     previous_code=a.get('code','') if isinstance(a,dict) else ''
     with lock:
      if read(p)['status']=='cancelled':return
      for folder in ('artifact','replay'):
       path=p/folder
       if path.exists():path.rename(p/f'{folder}-attempt-{attempt}')
      update(p,'model','retry_after_failure',attempt=attempt+1,error=None,features=None,sha=None,replay=None)
     prompt=get_prompt(s)+'\nRepair the previous script using this execution error. Return a complete corrected script. '+json.dumps({'previous_code':previous_code,'error':current.get('error')},ensure_ascii=False)
   except Exception as e:update(p,'failed','provider_failed',error=str(e))
  threading.Thread(target=go,daemon=True).start()
 return read(p)
@app.post('/api/jobs/{i}/reset')
def reset(i:str,x:Input):
 p=jd(i);previous=read(p)
 if previous['status'] not in ('done','failed','cancelled') or x.provider=='Mock':
  raise HTTPException(409,'请在任务结束后选择真实模型提供方')
 def tail(name,limit):
  path=p/name
  return path.read_text(errors='replace')[-limit:] if path.is_file() else None
 context=dict(parent=i,action='Regenerate or repair the script while preserving the original geometry requirements.',script=tail('answer.py',48000),error=previous.get('error'),log=tail('artifact.log',6000),replay=previous.get('replay'),features=previous.get('features'),geometry=tail('occ-evidence.json',6000))
 return create_run(Input(prompt=previous.get('original_prompt',previous['prompt']),provider=x.provider),context)

@app.get('/api/jobs/{i}/commands')
def commands(i:str):
 path=jd(i)/'artifact/commands.jsonl'
 rows=[]
 if path.is_file():
  for line in path.read_text(errors='replace').splitlines()[-240:]:
   try: rows.append(json.loads(line))
   except ValueError: pass
 return rows

@app.get('/api/jobs/{i}')
def get(i:str):
 p=jd(i); f=p/'events.jsonl'
 with lock:
  state=read(p)
  if state.get('error','').strip()=='FreeCAD exit 124:':
   state['error']='执行超时；旧运行未记录具体超时阶段'
   trace=p/'artifact'/'commands.jsonl'
   if trace.is_file() and any(x.get('label')=='保存模型' and x.get('state')=='完成' for x in (json.loads(line) for line in trace.read_text(encoding='utf-8').splitlines())):
    state['error']='特征预览导出超时；原任务未保留模型文件'
  return state|{'events':[json.loads(x) for x in f.read_text().splitlines()] if f.exists() else [],'occ_evidence_available':(p/'occ-evidence.json').is_file(),'model_file_available':(p/'artifact'/'answer.FCStd').is_file()}
@app.post('/api/jobs/{i}/cancel')
def cancel(i:str):
 p=jd(i)
 old=read(p)['status']
 if old in ('done','failed','cancelled'):return read(p)
 update(p,'cancelled','cancellation_requested')
 if old in ('building','replaying'):
  try:subprocess.run(['docker','stop','--time','1','geotree-e06-'+i+'-'+('artifact' if old=='building' else 'replay')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
  except subprocess.TimeoutExpired:pass
 return read(p)
@app.post('/bridge/claim')
def claim():
 with lock:
  for s in jobs():
   if s['provider']=='Codex' and s['status']=='queued':
    update(jd(s['id']),'model','codex_process_claimed')
    return {'id':s['id'],'prompt':get_prompt(s),'attempt':s.get('attempt',1)}
 return {}
@app.post('/bridge/claude/heartbeat')
def claude_heartbeat(packet:dict):
 with lock:
  claude_bridge.update(ready=packet.get('ready') is True,last_seen=time.monotonic())
 return {}

@app.post('/bridge/claude/claim')
def claude_claim():
 with lock:
  for s in jobs():
   if s['provider'] in ('Claude','Claude Code') and s['status']=='queued':
    update(jd(s['id']),'model','claude_process_claimed')
    return {'id':s['id'],'prompt':get_prompt(s),'attempt':s.get('attempt',1)}
 return {}

@app.post('/bridge/claude/{i}/result')
def claude_result(i:str,packet:dict):
 p=jd(i)
 with lock:
  s=read(p)
  if s['provider'] not in ('Claude','Claude Code') or s['status']!='model':raise HTTPException(409)
  if 'error' in packet:update(p,'failed','claude_failed',error=packet['error']);return {}
  if not isinstance(packet.get('action'),dict):raise HTTPException(400)
  update(p,'building','claude_response_received')
 threading.Thread(target=execute,args=(p,packet['action'],packet.get('usage',{}),packet.get('model','Claude Code')),daemon=True).start()
 return {}

@app.post('/bridge/{i}/event')
def event(i:str,packet:dict):
 p=jd(i)
 if read(p)['status']=='model':update(p,event='codex.'+str(packet.get('type','unknown')),provider_event=packet)
 return {}
@app.post('/bridge/{i}/result')
def result(i:str,packet:dict):
 p=jd(i)
 with lock:
  if read(p)['status']!='model':raise HTTPException(409)
  if 'error' in packet:update(p,'failed','codex_failed',error=packet['error']);return {}
  update(p,'building','codex_response_received')
 threading.Thread(target=execute,args=(p,packet['action'],packet.get('usage',{}),packet.get('model','gpt-6.2-sol')),daemon=True).start()
 return {}
@app.get('/api/jobs/{i}/file/{name}')
def file(i:str,name:str):
 p=jd(i)
 if name in ('answer.py','events.jsonl'):f=p/name
 elif re.fullmatch(r'answer\.FCStd|steps\.json|step-[0-9]+\.(json|stl)',name):f=p/'artifact'/name
 else:raise HTTPException(404)
 if not f.is_file():raise HTTPException(404)
 return FileResponse(f,filename=name)
def synthetic_case():
 from . import repair_runner as runner
 d=DATA.parent/'demo'; d.mkdir(parents=True,exist_ok=True)
 c=d/('case-'+uuid.uuid4().hex); c.mkdir()
 for name in ('answer.py','contract.json','instruction.md'):
  (c/name).write_bytes((ROOT/'examples/demo'/name).read_bytes())
 result=runner.run(runner.mounts(c,c/'answer.py'),runner.BUILD+'cp /app/answer.FCStd /out/answer.FCStd',c/'build')
 if result['rc']!=0:raise HTTPException(503,'FreeCAD demo unavailable: check Docker and configured image')
 (c/'answer.FCStd').write_bytes((c/'build/answer.FCStd').read_bytes())
 return c

@app.post('/api/demo/inspect')
def inspect():
 from . import repair_runner as runner
 c=synthetic_case()
 _,data=runner.certify(c)
 return data['before']|{'public_sha256':runner.sha(c/'instruction.md'),'mode':'SYNTHETIC / LIVE READ-ONLY INSPECTION'}

@app.get('/api/benchmark')
def benchmark():return json.loads((ROOT/'configs/benchmark_e06.json').read_text())


@app.post('/api/jobs/{i}/clarify')
def clarify(i:str,x:Input):
 p=jd(i);s=read(p)
 if s['status']!='failed' or s['provider']!='Codex' or s.get('attempt',1)!=1 or (p/'artifact').exists() or not 1<=len(x.prompt.strip())<=6000:
  raise HTTPException(409,'One clarification only, before first CAD execution')
 return update(p,'queued','user_clarification_same_session',prompt=x.prompt,original_prompt=s['prompt'],attempt=2,error=None)

@app.post('/api/demo/repair')
def repair_demo():
 from . import repair_runner as runner
 c=synthetic_case();r=DATA.parent/'demo'/('repair-'+uuid.uuid4().hex)
 data=runner.attempt(c,r,runner.rule(runner.parse_contract(c)),runner.facts(c))|{'evidence_path':r.name,'scope':'E05 SYNTHETIC / LIVE isolated repair'}
 if data['status']=='ACCEPTED':
  data['previews']={}
  for arm,file in [('before',c/'answer.FCStd'),('after',r/'accepted/answer.FCStd')]:
   m=preview_existing(file,r/('mesh-'+arm));t=m['steps'][-1]
   data['previews'][arm]=t|{'url':'/api/demo/repair-mesh/'+r.name+'/'+arm+'/'+t['mesh'],'sha':m['artifact_sha256']}
 return data

@app.get('/api/demo/repair-mesh/{i}/{arm}/{name}')
def repair_mesh(i:str,arm:str,name:str):
 if not re.fullmatch(r'repair-[a-f0-9]{32}',i) or arm not in ('before','after') or not re.fullmatch(r'step-[0-9]+\.json',name):raise HTTPException(404)
 p=DATA.parent/'demo'/i/('mesh-'+arm)/name
 if not p.is_file():raise HTTPException(404)
 return FileResponse(p)


@app.get('/api/jobs/{i}/occ')
def verified_evidence(i:str):
 p=jd(i);ev=p/'occ-evidence.json'
 if not ev.is_file():raise HTTPException(404,'No separate OCC evidence archived for this job')
 x=json.loads(ev.read_text())
 if x['artifact_sha256']!=sha(p/'artifact/answer.FCStd'):raise HTTPException(409,'Artifact changed since measurement')
 return x|{'mode':'STORED INDEPENDENT OCC EVIDENCE'}

@app.get('/api/benchmark/export/{name}')
def benchmark_export(name:str):
 if name not in BENCHMARK_EXPORTS:
  raise HTTPException(404)
 p=ROOT/'docs/presentation'/name
 if not p.is_file():raise HTTPException(404)
 return FileResponse(p,filename=name)

# Portable benchmark snapshots only; no runner state or raw trace in this release.
BENCHMARK_EXPORTS = frozenset(
    ['benchmark_results.csv', 'benchmark_results.json', 'benchmark_chart.svg', 'benchmark_chart.png',
     'benchmark-artifact-previews.png', 'geotree_create30_studio.jpg']
    + ['geotree_create30_' + name for name in (
        'comparison.svg', 'comparison.png', 'tasks.svg', 'tasks.png',
        'efficiency.svg', 'efficiency.png', 'scores.csv', 'results.json', 'summary.md')]
)

@app.get('/api/create30')
def create30_snapshot():
    return json.loads((ROOT / 'docs/presentation/geotree_create30_results.json').read_text(encoding='utf-8'))

@app.get('/api/library')
def library():
 tasks=json.loads((FRONT/'library/tasks.json').read_text(encoding='utf-8'))
 scores=ROOT/'.geotree/create30-priority/scores.csv'
 try:
  with scores.open(encoding='utf-8',newline='') as stream:
   rewards={row['task']:float(row['reward']) for row in csv.DictReader(stream) if row['status']=='SCORED'}
 except FileNotFoundError:
  return tasks
 for task in tasks:
  if task['id'] in rewards:task['rerunReward']=rewards[task['id']]
 return tasks

@app.get('/api/library/{task}/drawing')
def library_drawing(task:str):
 if not re.fullmatch(r'freecad-[0-9a-f]{10,11}',task):raise HTTPException(404)
 image=FRONT/'library'/(task+'.png')
 if not image.is_file():raise HTTPException(404)
 return FileResponse(image)

@app.get('/api/library/{task}/model-preview')
def library_model_preview(task:str):
 if not re.fullmatch(r'freecad-[0-9a-f]{10,11}',task):raise HTTPException(404)
 image=FRONT/'library'/(task+'-model.png')
 if not image.is_file():raise HTTPException(404)
 return FileResponse(image)
