"""Server-only Responses SSE adapter. Paid requests require explicit operator opt-in."""
import json,os,time,urllib.request
from pathlib import Path

KEY_FILE=Path.home()/'.config'/'geotree'/'deepseek-key'
def configured_key():
 try:
  if KEY_FILE.is_file():return KEY_FILE.read_text(encoding='utf-8').strip()
 except OSError:pass
 return os.getenv('DEEPSEEK_API_KEY','') if os.getenv('GEOTREE_DEEPSEEK_APPROVED')=='1' else ''
def save_key(key):
 key=key.strip()
 if not key or len(key)>512 or any(c.isspace() for c in key):raise ValueError('请输入有效的 API 密钥')
 KEY_FILE.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 if os.name!='nt':os.chmod(KEY_FILE.parent,0o700)
 fd=os.open(str(KEY_FILE),os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w',encoding='utf-8') as stream:stream.write(key)
 if os.name!='nt':os.chmod(KEY_FILE,0o600)
def available():return bool(configured_key())
def _call_once(prompt,emit,transport,key):
 payload={'model':'deepseek-flash','input':prompt,'stream':True,'max_output_tokens':int(os.getenv('DEEPSEEK_MAX_OUTPUT_TOKENS','131072'))}
 req=urllib.request.Request('https://api.deepseek.com/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','Accept':'text/event-stream'})
 final=None;parts=[]
 with transport(req,timeout=90) as stream:
  for raw in stream:
   if not raw.startswith(b'data: '):continue
   s=raw[6:].strip()
   if s==b'[DONE]':break
   e=json.loads(s);t=e.get('type')
   if t=='response.output_text.delta':parts.append(e['delta']);emit('response.output_text.delta',{'characters':len(e['delta'])})
   elif t=='response.completed':
    final=e['response']
    break
   elif t in ('error','response.failed','response.incomplete'):
    detail=e.get('response') or {}
    reason=(detail.get('incomplete_details') or {}).get('reason')
    error=detail.get('error') or {}
    raise RuntimeError(t+':'+json.dumps({'reason':reason,'error':error},ensure_ascii=False)[:400])
 if final is None:raise RuntimeError('DeepSeek stream missing completion')
 if not parts:parts=[c['text'] for o in final.get('output',[]) for c in o.get('content',[]) if c.get('type')=='output_text']
 return json.loads(''.join(parts)),final.get('usage',{}),final.get('model','unreported')
def call(prompt,emit,transport=urllib.request.urlopen,key=None):
 if key is None:
  if not available():raise RuntimeError('DeepSeek NOT_CONFIGURED or not authorized')
  key=configured_key()
 for attempt in range(3):
  try:return _call_once(prompt,emit,transport,key)
  except RuntimeError as exc:
   if attempt==2 or 'missing completion' not in str(exc):raise
   time.sleep(3 if attempt==0 else 10)
  except OSError:
   if attempt==2:raise
   time.sleep(3 if attempt==0 else 10)
