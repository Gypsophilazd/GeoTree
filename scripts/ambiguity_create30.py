"""Opt-in Create-30 perturbation/clarification preparation and scoring.

Public reference descriptions and proposed edits are stored outside the agent
workspace. Model audits are fallible; generated data remains reviewable.
No command is invoked when the normal benchmark entry points are used.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'src'))
sys.path.insert(0, str(ROOT/'scripts'))
from geotree.ambiguity import NOT_SPECIFIED, TOO_BROAD, clarify, digest, instruction_for_build, numeric_values, perturb
from run_deepseek_create30 import DATASET, HARBOR, task_ids
from run_remaining70 import execute

LAST_CONTEXT={}

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def report(scores, tasks):
    rows=[]
    for task in tasks:
        folders=sorted(p for p in (scores/task).iterdir() if p.is_dir()) if (scores/task).is_dir() else []
        if len(folders)>1:raise ValueError('multiple trials: '+task)
        if not folders:
            rows.append({'task':task,'status':'PENDING','raw_reward':None})
            continue
        work=folders[0]; summary=work/'summary.json'
        if not summary.is_file():
            rows.append({'task':task,'status':'RUNNING_OR_INTERRUPTED','raw_reward':None,'trial_path':str(work)})
            continue
        data=read(summary); timing=read(work/'timing.json') if (work/'timing.json').exists() else {}
        calls=[read(p) for p in (work/'relay').glob('usage-*.json')]
        raw=data.get('reward')
        rows.append({'task':task,'status':'SCORED' if raw is not None else 'UNSCORED',
            'raw_reward':raw,'run_status':data.get('status'),'error':data.get('error'),
            'wall_seconds':timing.get('total_seconds'),'trial_path':str(work),'model_calls':len(calls),
            'input_tokens':sum(int(u.get('input_tokens') or 0) for u in calls),
            'cached_input_tokens':sum(int(u.get('cached_input_tokens') or 0) for u in calls),
            'output_tokens':sum(int(u.get('output_tokens') or 0) for u in calls),
            'has_script':any(work.glob('jobs/*/*/artifacts/**/answer.py')),
            'has_fcstd':any(work.glob('jobs/*/*/artifacts/**/answer.FCStd'))})
    scored=[r['raw_reward'] for r in rows if r['status']=='SCORED']
    final=[r for r in rows if r['status'] in ('SCORED','UNSCORED')]
    overview={'total':len(tasks),'final':len(final),'scored':len(scored),
              'scored_zero':sum(x==0 for x in scored),'unscored_final':len(final)-len(scored),
              'mean_scored':sum(scored)/len(scored) if scored else None,
              'mean_scored_denominator':len(scored),
              'mean_all_failures_zero':sum(scored)/len(tasks) if len(final)==len(tasks) else None,
              'policy':'raw null means unscored; all-task mean treats unscored as zero only after all tasks finish',
              'rows':rows}
    save(scores/'overview.json',overview)
    fields=['task','status','raw_reward','run_status','error','wall_seconds','trial_path','model_calls',
            'input_tokens','cached_input_tokens','output_tokens','has_script','has_fcstd']
    with (scores/'report.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)


def preparation_status(out, tasks):
    usage=[]
    for file in (out/'private').glob('*/usage/*.json'):
        data=read(file)
        usage.extend(data.get('usage') or [])
    inp=sum(int(u.get('input_tokens') or 0) for u in usage)
    cached=sum(int(u.get('cached_input_tokens') or 0) for u in usage)
    output=sum(int(u.get('output_tokens') or 0) for u in usage)
    records=[read(p) for p in (out/'private'/t/'clarification.json' for t in tasks) if p.is_file()]
    metrics=[r['metrics'] for r in records if 'metrics' in r]
    return {'tasks':len(tasks),
            'perturbations':sum((out/'private'/t/'perturbation.json').is_file() for t in tasks),
            'clarifications':len(records),
            'clarification_ready':sum(r.get('status')=='ready' for r in records),
            'questions_asked':sum(m['questions'] for m in metrics),
            'tasks_where_perturbed_value_was_recovered':sum(m['perturbation_resolved'] for m in metrics),
            'completed_model_calls_with_usage':len(usage), 'input_tokens_including_cached':inp,
            'cached_input_tokens':cached,'output_tokens':output,'total_tokens':inp+output}


def clarification_metrics(result, edits):
    """Scored after the fact against the private edit record; never shown to any model."""
    answers=' '.join(item['answer'] for item in result['history']
                     if item['answer'] not in (NOT_SPECIFIED,TOO_BROAD))
    def found(reference):
        numbers=numeric_values(reference)
        return numbers<=numeric_values(answers) if numbers else reference.lower() in answers.lower()
    return {'questions':len(result['history']),'rounds':result['rounds'],
            'withheld':len(result.get('withheld',[])),
            'not_specified':sum(item['answer']==NOT_SPECIFIED for item in result['history']),
            'perturbation_resolved':all(found(e['answer']) for e in edits)}


def freeze_score_config(scores, mode):
    files=['scripts/ambiguity_create30.py','scripts/run_remaining70.py','src/geotree/ambiguity.py',
           'studio/benchmark/e06_agent.py','src/geotree/enhanced_agent_l.py',
           # modeling inputs only; the text-stage provider is recorded per call
           'src/geotree/paired_agent.py','src/geotree/nosearch.py','bridge/windows/job_relay.py']
    config={'mode':mode,'model':'gpt-6.2-sol','effort':'high','agent':'RecoveryAgent',
            'dataset':'gnucleus-ai/cad-bench@sha256:8a786725d3648a76282fc5868df06da3d5e00d603f283573a53430803465d78a',
            'harbor_attempts':1,'harbor_retries':0,'prior_script':False,'independent_verifier':True,
            'budget':{'decisions':4,'cad_runs':2,'model_timeout_s':600,'cad_timeout_s':60,
                      'trial_wall_s':2600,'token_soft':200000,'concurrency':1},
            'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}}
    path=scores/'run-config.json'
    if path.exists():
        if read(path)!=config:raise ValueError('score configuration drift; use a fresh output')
    else:save(path,config)


def freeze_perturbations(out, tasks):
    manifest={}
    for task in tasks:
        data=read(out/'private'/task/'perturbation.json')
        original=(DATASET/task/'instruction.md').read_text(encoding='utf-8').strip()
        if (data.get('task')!=task or data.get('original_sha256')!=digest(original)
                or data.get('perturbed_sha256')!=digest(data.get('perturbed',''))
                or data.get('review_status') not in ('model_audited','approved')):
            raise ValueError('invalid perturbation: '+task)
        edits=data.get('edits')
        if not isinstance(edits,list) or len(edits)!=data.get('count'):
            raise ValueError('invalid perturbation edits: '+task)
        if data.get('kind') not in ('underspec','conflict'):raise ValueError('invalid perturbation kind: '+task)
        reconstructed=original
        for edit in edits:
            if not isinstance(edit,dict) or set(edit)!={'before','after','question','answer'} or any(not isinstance(v,str) for v in edit.values()):
                raise ValueError('invalid edit schema: '+task)
            before,after,answer=edit['before'],edit['after'],edit['answer']
            if not before or not answer or answer not in original or reconstructed.count(before)!=1 or before==after:
                raise ValueError('invalid edit binding: '+task)
            if data['kind']=='underspec' and answer in after:raise ValueError('missing value still present: '+task)
            if data['kind']=='conflict' and (answer not in reconstructed.replace(before,after,1) or not (numeric_values(after)-numeric_values(before))):
                raise ValueError('invalid conflict edit: '+task)
            reconstructed=reconstructed.replace(before,after,1)
        if reconstructed!=data['perturbed']:raise ValueError('perturbation differs from edits: '+task)
        manifest[task]={'original_sha256':data['original_sha256'],'perturbed_sha256':data['perturbed_sha256'],
                        'kind':data['kind'],'count':data['count']}
    path=out/'frozen-manifest.json'
    if path.exists() and read(path)!=manifest:raise ValueError('frozen perturbations changed')
    for task in tasks:
        text=read(out/'private'/task/'perturbation.json')['perturbed']
        public=out/'public'/task/'instruction.md'
        public.parent.mkdir(parents=True,exist_ok=True)
        if public.exists() and digest(public.read_text(encoding='utf-8'))!=digest(text):
            raise ValueError('public perturbation changed: '+task)
        public.write_text(text,encoding='utf-8',newline='')
    if not path.exists():save(path,manifest)
    return manifest


PROVIDERS={'claude':'Claude','codex':'Codex','codex-api':'Codex API Key','deepseek':'DeepSeek Flash'}


class Model:
    """Text-stage model (perturb / clarify / simulated user). CAD modeling uses job_relay instead."""
    def __init__(self, directory, provider='claude'):
        self.directory = directory
        self.counter = 0
        self.session = uuid.uuid4().hex
        self.provider = PROVIDERS[provider]

    def __call__(self, stage, prompt):
        self.counter += 1
        self.directory.mkdir(parents=True, exist_ok=True)
        from studio.backend.model_calls import call
        try:
            reply,usage,model=call(self.provider,stage,prompt)
        except (ValueError,RuntimeError,OSError,subprocess.TimeoutExpired):
            raise
        except Exception as exc:
            # API client errors become a recorded STOP instead of a bare traceback.
            raise RuntimeError(f'{stage} model call failed: {type(exc).__name__}: {str(exc)[:300]}') from exc
        # Simulator prompts contain the source text; keep usage and response, not prompts.
        ledger=self.directory/f'{self.session}-{self.counter:04d}-{stage}.json'
        save(ledger,{'stage':stage,'model':model,'usage':[usage],'exit_code':0,'response':reply})
        return reply


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['preflight','status','perturb','freeze','clarify','score'])
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--task',action='append')
    parser.add_argument('--kind',choices=['underspec','conflict','mixed'],default='mixed',
                        help='mixed fixes the first 15 tasks to missing information and the last 15 to conflict')
    parser.add_argument('--count',type=int,default=1)
    parser.add_argument('--max-rounds',type=int,default=None)
    parser.add_argument('--mode',choices=['perturbed','clarified'],default='perturbed')
    parser.add_argument('--provider',choices=sorted(PROVIDERS),default='claude',
                        help='model for perturb/clarify only; score always models with Codex gpt-6.2-sol high')
    args=parser.parse_args()
    tasks=task_ids()
    selected=args.task or tasks
    if len(set(selected))!=len(selected) or not set(selected)<=set(tasks):parser.error('invalid or duplicated task')
    out=args.output.resolve()
    if args.stage=='preflight':
        print(json.dumps({'tasks':len(tasks),'selected':len(selected),'separate_verifier':True,'model_calls':0}))
        return
    if args.stage=='status':
        print(json.dumps(preparation_status(out,tasks),ensure_ascii=False))
        return
    if args.stage=='freeze':
        if args.task:parser.error('freeze requires the whole task set')
        print(json.dumps({'frozen_tasks':len(freeze_perturbations(out,tasks))}))
        return
    out.mkdir(parents=True,exist_ok=True)
    for task in selected:
        LAST_CONTEXT.update(output=out,task=task,stage=args.stage)
        kind=('underspec' if tasks.index(task)<15 else 'conflict') if args.kind=='mixed' else args.kind
        original=(DATASET/task/'instruction.md').read_text(encoding='utf-8').strip()
        private=out/'private'/task
        perturb_path=private/'perturbation.json'
        if args.stage=='perturb':
            if perturb_path.exists():
                prev=read(perturb_path)
                if prev.get('original_sha256')!=digest(original) or prev.get('kind')!=kind or prev.get('count')!=args.count or prev.get('perturbed_sha256')!=digest(prev['perturbed']):raise ValueError('existing perturbation differs: '+task)
                print(task,'already prepared',flush=True);continue
            model=Model(private/'usage',args.provider)
            # An interrupted run leaves a proposal that was never audited: audit that one
            # instead of resampling. A proposal the audit rejected needs a person to look.
            for file in (private/'usage').glob('*-perturb_audit.json'):
                if (read(file).get('response') or {}).get('pass') is False:
                    raise ValueError('audit rejected an earlier proposal, review it first: '+task)
            proposals=[(f,read(f)['response']) for f in (private/'usage').glob('*-perturb.json') if 'response' in read(f)]
            if len(proposals)>1:raise ValueError('multiple saved proposals, review them first: '+task)
            proposal_source=proposals[0][0].name if proposals else None
            def call(stage,prompt):
                return proposals[0][1] if proposals and stage=='perturb' else model(stage,prompt)
            result=perturb(original,call,kind,args.count)
            if proposal_source:result['proposal_source']=proposal_source
            result['task']=task
            save(perturb_path,result)
            print(task,'model_audited',flush=True)
            continue
        data=read(perturb_path)
        if data['task']!=task or data['original_sha256']!=digest(original) or data['perturbed_sha256']!=digest(data['perturbed']):
            raise ValueError('perturbation binding mismatch: '+task)
        if data.get('review_status') not in ('model_audited','approved'):raise ValueError('unreviewed perturbation: '+task)
        manifest=read(out/'frozen-manifest.json')
        if manifest.get(task,{}).get('perturbed_sha256')!=data['perturbed_sha256']:
            raise ValueError('perturbation does not match frozen manifest: '+task)
        if args.stage=='clarify':
            path=private/'clarification.json'
            if path.exists():
                prev=read(path)
                if prev.get('perturbed_sha256')!=data['perturbed_sha256'] or prev.get('max_rounds')!=args.max_rounds:raise ValueError('existing clarification differs: '+task)
                print(task,'already clarified',flush=True);continue
            result=clarify(data['perturbed'],original,Model(private/'usage',args.provider),args.max_rounds)
            result.update(task=task,perturbed_sha256=data['perturbed_sha256'],max_rounds=args.max_rounds,review_status='model_audited')
            result['metrics']=clarification_metrics(result,data['edits'])
            save(path,result)
            print(task,result['status'],'questions',result['metrics']['questions'],
                  'resolved',result['metrics']['perturbation_resolved'],flush=True)
            continue
        instruction=data['perturbed']
        if args.mode=='clarified':
            result=read(private/'clarification.json')
            if result.get('review_status') not in ('model_audited','approved') or result.get('perturbed_sha256')!=data['perturbed_sha256'] or result.get('description')!=data['perturbed']:
                raise ValueError('review and approve matching clarification: '+task)
            if result.get('status')!='ready':
                # Modeling starts only after the agent says nothing is missing or conflicting.
                print(task,'skipped: clarification status',result.get('status'),flush=True)
                continue
            instruction=instruction_for_build(result)
        scores=out/'scores'/args.mode
        freeze_score_config(scores,args.mode)
        if (scores/task).exists():
            trials=[p for p in (scores/task).iterdir() if p.is_dir()]
            if len(trials)!=1 or not (trials[0]/'summary.json').is_file():
                raise RuntimeError('interrupted or multiple trials require inspection: '+task)
            report(scores,tasks)
            print(task,'already scored or terminal',flush=True)
            continue
        os.environ['GEOTREE_L_RUN_APPROVED']='EXPLICIT_PAIR_APPROVAL'
        row=execute(DATASET/task,'create',None,scores,HARBOR,'codex',use_prior=False,agent_instruction=instruction)
        trial=Path(row.get('path') or '')
        error_file=trial/'relay'/'relay-error.json'
        if row['status']!='SCORED' and error_file.is_file() and read(error_file).get('detail')=='codex_usage_limit':
            # Out of quota is not a result: set the trial aside so a later run redoes this task.
            aside=out/'scores'/(args.mode+'-interrupted')/task
            aside.mkdir(parents=True,exist_ok=True)
            shutil.move(str(trial),str(aside/trial.name))
            (scores/task).rmdir()
            report(scores,tasks)
            print('STOP Codex usage limit; run the same command again after it resets.',flush=True)
            sys.exit(75)
        report(scores,tasks)
        print(task,row['status'],row['reward'],flush=True)


if __name__=='__main__':
    try:
        main()
    except (ValueError,RuntimeError,OSError,TimeoutError,subprocess.TimeoutExpired,json.JSONDecodeError) as exc:
        if LAST_CONTEXT:
            save(LAST_CONTEXT['output']/'private'/LAST_CONTEXT['task']/(LAST_CONTEXT['stage']+'-error.json'),
                 {'task':LAST_CONTEXT['task'],'stage':LAST_CONTEXT['stage'],'error_type':type(exc).__name__,
                  'message':str(exc)[:500]})
        print('STOP',type(exc).__name__,str(exc)[:500],file=sys.stderr,flush=True)
        sys.exit(1)
