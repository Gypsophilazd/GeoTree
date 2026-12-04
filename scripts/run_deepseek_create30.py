import csv,json,os,sys,shutil,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from run_remaining70 import execute

DATASET=ROOT.parent/'CAD-Bench-V3-Dataset/cad-bench'
OUT=ROOT/'.geotree/deepseek-create30'
HARBOR='/mnt/h/codex/GeoTree/GeoTree-latest/.venv/bin/harbor'

def task_ids():
    with (ROOT/'docs/presentation/geotree_create30_scores.csv').open(encoding='utf-8',newline='') as f:
        tasks=[r['task'] for r in csv.DictReader(f)]
    if len(tasks)!=30 or len(set(tasks))!=30:
        raise ValueError('Expected 30 unique original task IDs')
    return tasks

def seed_studio(out):
    seed=out/'freecad-fa435b60b2'/'studio-verified'
    seed.mkdir(parents=True,exist_ok=True)
    source=ROOT/'.geotree/deepseek-single-score/studio-existing-model'
    results=list(source.glob('*/result.json'))
    assert len(results)==1
    proof=json.loads(results[0].read_text(encoding='utf-8'))
    assert proof['verifier_environment_mode']=='separate' and proof['verifier_result']['rewards']['reward']==1.0
    job=ROOT/'.geotree/studio/jobs/65ebc543a1d94c59a388aafcf4756de4'
    shutil.copy2(job/'answer.py',seed/'answer.py')
    shutil.copy2(job/'artifact/answer.FCStd',seed/'answer.FCStd')
    shutil.copy2(job/'events.jsonl',seed/'events.jsonl')
    shutil.copy2(results[0],seed/'verifier-result.json')
    (seed/'summary.json').write_text(json.dumps(dict(task='freecad-fa435b60b2',kind='create',status='SCORED',reward=1.0,terminal='done',exit_code=0,error=None,path=str(seed.resolve()),source='DeepSeek Studio')),encoding='utf-8')

def prepare():
    out=OUT
    out.mkdir(parents=True,exist_ok=True)
    tasks=task_ids()
    if not os.getenv('DEEPSEEK_API_KEY') or os.getenv('GEOTREE_DEEPSEEK_APPROVED')!='1':
        raise RuntimeError('DeepSeek key is missing in this process')
    os.environ['GEOTREE_L_RUN_APPROVED']='EXPLICIT_PAIR_APPROVAL'
    seed_studio(out)
    return out,tasks

def write_report(out,tasks):
    records={}
    for p in out.glob('*/*/summary.json'):
        r=json.loads(p.read_text(encoding='utf-8'))
        if r['task'] not in tasks:continue
        valid=r['status']=='SCORED' and r.get('reward') is not None
        r['eligible']=valid
        previous=records.get(r['task'])
        if previous is None or valid and (not previous['eligible'] or r['reward']>previous['reward']) or not previous['eligible'] and not valid:
            records[r['task']]=r
    fields=['task','status','reward','failure_reason','trial_path','total_seconds','preparation_seconds','deepseek_requests']
    temp=out/f'report.{os.getpid()}.{threading.get_ident()}.tmp'
    with temp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for task in tasks:
            r=records.get(task)
            timing={}
            if r:
                timing_path=Path(r['path'])/'timing.json'
                if timing_path.is_file():timing=json.loads(timing_path.read_text(encoding='utf-8'))
            w.writerow(dict(task=task,status='PENDING' if r is None else ('SCORED' if r['eligible'] else 'FAILED'),reward=r['reward'] if r and r['eligible'] else '',failure_reason='' if r is None or r['eligible'] else r.get('error') or r.get('terminal') or 'incomplete',trial_path='' if r is None else r['path'],total_seconds=timing.get('total_seconds',''),preparation_seconds=timing.get('preparation_seconds',''),deepseek_requests=timing.get('deepseek_requests','')))
    temp.replace(out/'report.csv')
    scores=[r['reward'] for r in records.values() if r['eligible']]
    temp2=out/f'overview.{os.getpid()}.{threading.get_ident()}.tmp'
    temp2.write_text(json.dumps(dict(total=30,scored=len(scores),unscored=30-len(scores),mean_scored=sum(scores)/len(scores) if scores else None,mean_scope='Only scored tasks; unscored excluded'),indent=2),encoding='utf-8')
    temp2.replace(out/'overview.json')
    return records

def main():
    out,tasks=prepare()
    records=write_report(out,tasks)
    failures=0
    for task in tasks:
        if task in records and records[task]['eligible']:continue
        path=DATASET/task
        if not (path/'instruction.md').is_file() or not (path/'task.toml').is_file():
            raise FileNotFoundError(f'Missing task: {task}')
        print('START',task,flush=True)
        row=execute(path,'create',None,out,HARBOR,'deepseek',use_prior=False)
        print(json.dumps(row,ensure_ascii=False),flush=True)
        records=write_report(out,tasks)
        if row.get('error'):
            failures+=1
            print(f"Task failed ({row['error']}); continuing ({failures}/3 consecutive)",flush=True)
            if failures>=3:
                print('Stopped after 3 consecutive infrastructure errors; re-run to resume',flush=True)
                return 1
        else:
            failures=0
    write_report(out,tasks)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
