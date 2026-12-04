"""Start the local GeoTree Studio and its Windows Codex bridge."""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'.geotree/studio/unified-jobs'
LOGS=ROOT/'.geotree/studio/launcher'
URL='http://127.0.0.1:18965'
WSL_ROOT='/mnt/h/codex/GeoTree/GeoTree-Engineering'
WSL_DATA=WSL_ROOT+'/.geotree/studio/unified-jobs'
FLAGS=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP

def run(args,timeout=20):
 return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW)

def check(args,label,timeout=20):
 try:r=run(args,timeout)
 except (OSError,subprocess.TimeoutExpired) as e:raise RuntimeError(label+'：'+str(e)) from e
 if r.returncode:raise RuntimeError(label+'，请检查相关程序或配置。')
 return r

def find_codex():
 """Find the CLI even when Explorer's PATH lacks the Codex app directory."""
 configured=os.environ.get('GEOTREE_CODEX_EXE')
 if configured and Path(configured).is_file():return configured
 found=shutil.which('codex')
 if found:return found
 command='[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Get-AppxPackage -Name OpenAI.Codex | ForEach-Object { $_.InstallLocation }'
 try:
  result=run(['powershell','-NoProfile','-Command',command],20)
  if result.returncode==0:
   for location in result.stdout.decode('utf-8-sig',errors='replace').splitlines():
    candidate=Path(location.strip())/'app'/'resources'/'codex.exe'
    if candidate.is_file():return str(candidate)
 except (OSError,subprocess.TimeoutExpired):pass
 return None

def alive(pid):
 if not pid:return False
 try:
  import ctypes
  handle=ctypes.windll.kernel32.OpenProcess(0x1000,False,int(pid))
  if not handle:return False
  code=ctypes.c_ulong()
  ok=ctypes.windll.kernel32.GetExitCodeProcess(handle,ctypes.byref(code))
  ctypes.windll.kernel32.CloseHandle(handle)
  return bool(ok and code.value==259)
 except (OSError,ValueError):return False

def bridge_running():
 pidfile=LOGS/'bridge.pid'
 try:pid=int(pidfile.read_text().strip())
 except (OSError,ValueError):return False
 if not alive(pid):return False
 # A reused PID must not be mistaken for the GeoTree bridge.
 cmd=['powershell','-NoProfile','-Command',f'(Get-CimInstance Win32_Process -Filter "ProcessId = {pid}").CommandLine']
 try:return 'studio_bridge.py' in run(cmd,10).stdout.decode('utf-8',errors='replace')
 except (OSError,subprocess.TimeoutExpired):return False

def health():
 try:
  with urllib.request.urlopen(URL+'/api/health',timeout=3) as r:return json.load(r)
 except (OSError,ValueError,urllib.error.URLError):return None

def port_open():
 with socket.socket() as s:
  s.settimeout(1)
  return s.connect_ex(('127.0.0.1',18965))==0

def launch(args,log,env=None):
 with (LOGS/log).open('ab') as f:
  return subprocess.Popen(args,cwd=str(ROOT),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=env,creationflags=FLAGS,close_fds=True)

def merge_history():
 DATA.mkdir(parents=True,exist_ok=True)
 copied=0; skipped=[]
 for source in (ROOT/'.geotree/studio/jobs',ROOT/'.geotree/studio/chatgpt-parallel'):
  if not source.is_dir():continue
  for old in source.iterdir():
   if not old.is_dir() or len(old.name)!=32 or any(c not in '0123456789abcdef' for c in old.name):continue
   state=old/'state.json'
   if not state.is_file():continue
   try:job=json.loads(state.read_text(encoding='utf-8'))
   except (ValueError,OSError):skipped.append(old.name+'（记录无法读取）');continue
   if job.get('id')!=old.name:skipped.append(old.name+'（编号不一致）');continue
   if job.get('status') in ('queued','model','building','replaying'):
    skipped.append(old.name+'（原服务仍在运行）');continue
   target=DATA/old.name
   if target.exists():
    try:
     prior=json.loads((target/'state.json').read_text(encoding='utf-8'))
     if prior!=job:skipped.append(old.name+'（同编号记录不同，未覆盖）')
    except (OSError,ValueError):skipped.append(old.name+'（已有记录无法读取）')
    continue
   temp=DATA/(old.name+'.copying')
   if temp.exists():skipped.append(old.name+'（存在未完成的复制）');continue
   try:
    shutil.copytree(old,temp)
    if json.loads((temp/'state.json').read_text(encoding='utf-8'))!=job:raise ValueError('记录在复制时发生变化')
    temp.rename(target);copied+=1
   except (OSError,ValueError) as e:skipped.append(old.name+'（复制失败：'+str(e)+'）')
 return copied,skipped

def main():
 LOGS.mkdir(parents=True,exist_ok=True)
 print('1/5 检查 WSL 和项目环境…',flush=True)
 wsl=shutil.which('wsl')
 if not wsl:raise RuntimeError('找不到 WSL，请检查 Windows 的 WSL 安装。')
 check([wsl,'-d','Ubuntu','--','true'],'Ubuntu WSL 无法启动',60)
 check([wsl,'-d','Ubuntu','--','test','-x','/mnt/h/codex/GeoTree/GeoTree-latest/.venv/bin/python'],'找不到项目后端 Python 环境')
 print('2/5 检查 Docker Desktop…',flush=True)
 docker=shutil.which('docker')
 if not docker:raise RuntimeError('找不到 Docker，请检查 Docker Desktop 安装。')
 try:ready=run([docker,'info','--format','{{.ServerVersion}}'],10).returncode==0
 except (OSError,subprocess.TimeoutExpired):ready=False
 if not ready:
  desktop=Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Docker/Docker/Docker Desktop.exe'
  if not desktop.is_file():raise RuntimeError('Docker Desktop 未运行，且未找到启动程序。')
  subprocess.Popen([str(desktop)],creationflags=FLAGS,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  print('正在等待 Docker Desktop 启动（最多 3 分钟）…',flush=True)
  deadline=time.monotonic()+180
  while time.monotonic()<deadline:
   try:
    if run([docker,'info','--format','{{.ServerVersion}}'],10).returncode==0:ready=True;break
   except (OSError,subprocess.TimeoutExpired):pass
   time.sleep(3)
 if not ready:raise RuntimeError('Docker Desktop 未能及时启动，请先打开 Docker Desktop。')
 check([wsl,'-d','Ubuntu','--','docker','info','--format','{{.ServerVersion}}'],'WSL 无法连接 Docker，请检查 Docker Desktop 的 Ubuntu 集成',30)
 print('3/5 检查 FreeCAD 镜像…',flush=True)
 check([wsl,'-d','Ubuntu','--','docker','image','inspect','geotree/freecad:1.1.0'],'缺少本地 FreeCAD 镜像 geotree/freecad:1.1.0',30)
 check([wsl,'-d','Ubuntu','--','docker','run','--rm','--pull','never','--network','none','--entrypoint','/bin/bash','geotree/freecad:1.1.0','-c','command -v freecadcmd'],'FreeCAD 镜像内未找到 freecadcmd',45)
 print('4/5 整理历史并启动网页服务…',flush=True)
 copied,skipped=merge_history()
 print(f'统一历史目录：{DATA}；本次新增 {copied} 条。',flush=True)
 if skipped:
  print('以下历史未覆盖或暂未复制，原记录仍保留：',flush=True)
  for item in skipped:print('  '+item,flush=True)
 info=health()
 if info:
  if info.get('service')!='GeoTree Studio' or info.get('root')!=WSL_ROOT or info.get('data')!=WSL_DATA:
   raise RuntimeError('18965 端口上的 GeoTree 服务使用了其他项目或历史目录，请先处理端口冲突。')
 elif port_open():raise RuntimeError('18965 端口已被其他程序占用，请先关闭占用程序。')
 else:
  launch([wsl,'-d','Ubuntu','--cd',WSL_ROOT,'--','env','PYTHONPATH=src','GEOTREE_STUDIO_RUN_DIR='+WSL_DATA,'../GeoTree-latest/.venv/bin/python','-m','uvicorn','studio.backend.app:app','--host','127.0.0.1','--port','18965','--no-access-log'],'backend.log')
  deadline=time.monotonic()+45
  while time.monotonic()<deadline:
   info=health()
   if info:break
   time.sleep(1)
  if not info or info.get('service')!='GeoTree Studio' or info.get('root')!=WSL_ROOT or info.get('data')!=WSL_DATA:raise RuntimeError('网页服务未能正确启动，请查看 .geotree/studio/launcher/backend.log。')
 check([wsl,'-d','Ubuntu','--','curl','--fail','--silent',URL+'/api/providers'],'后端 API 无法访问')
 try:
  with urllib.request.urlopen(URL+'/',timeout=5) as response:
   if response.status!=200 or b'data-edition="Engineering"' not in response.read():raise ValueError('unexpected frontend')
 except (OSError,ValueError,urllib.error.URLError) as e:raise RuntimeError('前端页面无法正常读取。') from e
 print('5/5 检查 ChatGPT 登录并启动中继…',flush=True)
 codex=find_codex()
 if not codex:raise RuntimeError('找不到 Codex 命令，ChatGPT 中继无法启动。')
 login=run([codex,'login','status'],20)
 if login.returncode:print('提示：Codex 尚未登录，请在终端运行 codex login。网页仍可使用。',flush=True)
 if not bridge_running():
  env=os.environ.copy();env['GEOTREE_STUDIO_URL']=URL;env['GEOTREE_CODEX_EXE']=codex
  bridge=launch([sys.executable,str(ROOT/'bridge/windows/studio_bridge.py')],'bridge.log',env)
  time.sleep(1)
  if bridge.poll() is not None:raise RuntimeError('ChatGPT 中继启动失败，请查看 .geotree/studio/launcher/bridge.log。')
  (LOGS/'bridge.pid').write_text(str(bridge.pid),encoding='ascii')
 print('启动完成：'+URL,flush=True)
 print('如 DeepSeek 显示未配置，请在页面中点击 API-key 输入密钥。',flush=True)
 webbrowser.open(URL)

if __name__=='__main__':
 try:main()
 except Exception as e:
  print('\n启动失败：'+str(e),file=sys.stderr,flush=True)
  sys.exit(1)
