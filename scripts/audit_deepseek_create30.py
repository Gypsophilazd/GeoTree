"""Audit the DeepSeek Create-30 run: per-task evidence, rewards, and Codex baseline.

Reads .geotree/deepseek-create30/*/{trial}/summary.json produced by
run_deepseek_create30.py plus the independent verifier artifacts, and writes
audit.json / audit.csv. Never invents a reward: unscored tasks stay null.
"""
import argparse
import csv
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / '.geotree/deepseek-create30'
SCORES = ROOT / 'docs/presentation/geotree_create30_scores.csv'


def rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except Exception:
        return str(path)


def task_list():
    with SCORES.open(encoding='utf-8', newline='') as f:
        return [row['task'] for row in csv.DictReader(f)]


def codex_rows():
    with SCORES.open(encoding='utf-8', newline='') as f:
        return {row['task']: row for row in csv.DictReader(f)}


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except Exception:
        return None


def best_summary(task):
    records = []
    for path in (RUN / task).glob('*/summary.json'):
        saved = load_json(path)
        if not saved:
            continue
        saved['_summary_path'] = str(path)
        records.append(saved)
    if not records:
        return None

    def rank(r):
        valid = (
            r.get('status') == 'SCORED'
            and r.get('reward') is not None
        )
        try:
            mtime = Path(r['_summary_path']).stat().st_mtime
        except OSError:
            mtime = 0.0
        return (1 if valid else 0, (r.get('reward') if valid else -1.0), mtime)

    return max(records, key=rank)


def trial_dir(summary):
    path = Path(summary['path'])
    return path


def describe_artifacts(task, summary):
    trial = trial_dir(summary)
    info = {'trial': str(trial), 'script': None, 'model': None, 'logs': [], 'verifier': None,
            'timing': None}
    if not trial.is_dir():
        return info
    # seeded Studio trial (already scored before this batch)
    if (trial / 'answer.py').is_file() and summary.get('source'):
        info['script'] = str(trial / 'answer.py')
        if (trial / 'answer.FCStd').is_file():
            info['model'] = str(trial / 'answer.FCStd')
        if (trial / 'events.jsonl').is_file():
            info['logs'].append(str(trial / 'events.jsonl'))
        v = load_json(trial / 'verifier-result.json')
        if v:
            info['verifier'] = {
                'mode': v.get('verifier_environment_mode'),
                'reward': ((v.get('verifier_result') or {}).get('rewards') or {}).get('reward'),
            }
        if (trial / 'timing.json').is_file():
            info['timing'] = load_json(trial / 'timing.json')
        return info
    # normal harbor trial
    jobs = trial / 'jobs'
    job_dirs = [p for p in jobs.iterdir()] if jobs.is_dir() else []
    for job in job_dirs:
        if (job / 'job.log').is_file():
            info['logs'].append(str(job / 'job.log'))
    for result_json in sorted(trial.glob('jobs/*/*/result.json')):
        result = load_json(result_json) or {}
        info['verifier_mode'] = result.get('verifier_environment_mode')
        info['started_at'] = result.get('started_at')
        info['finished_at'] = result.get('finished_at')
    trial_logs = sorted(trial.glob('jobs/*/*/trial.log'))
    for p in trial_logs:
        info['logs'].append(str(p))
    for artifact in sorted(trial.glob('jobs/*/*/artifacts/**/answer.py')):
        info['script'] = str(artifact)
    for artifact in sorted(trial.glob('jobs/*/*/artifacts/**/answer.FCStd')):
        info['model'] = str(artifact)
    for trace in sorted(trial.glob('jobs/*/*/agent/trace.jsonl')):
        info['logs'].append(str(trace))
    verdict = {}
    for reward_json in sorted(trial.glob('jobs/*/*/verifier/reward.json')):
        verdict = load_json(reward_json) or {}
    details = {}
    for details_json in sorted(trial.glob('jobs/*/*/verifier/reward_details.json')):
        details = load_json(details_json) or {}
    info['verifier'] = {
        'mode': info.get('verifier_mode'),
        'reward': verdict.get('reward'),
        'geometry_similarity': details.get('geometry_similarity'),
        'cad_spec_consistency': details.get('cad_spec_consistency'),
        'combined': details.get('combined'),
        'geometry_reason': details.get('geometry_similarity_reason'),
        'spec_reason': details.get('cad_spec_consistency_reason'),
    }
    if (trial / 'harbor.log').is_file():
        info['logs'].insert(0, str(trial / 'harbor.log'))
    if (trial / 'timing.json').is_file():
        info['timing'] = load_json(trial / 'timing.json')
    return info


def running_task(tasks, summaries):
    """Newest trial dir that has a job but no summary yet."""
    best = None
    for task in tasks:
        if summaries.get(task):
            continue
        for log in (RUN / task).glob('*/harbor.log'):
            if not log.is_file() or log.stat().st_size == 0:
                continue
            mtime = log.stat().st_mtime
            if best is None or mtime > best[1]:
                best = (task, mtime)
    return best[0] if best else None


def build(include_running=True):
    tasks = task_list()
    codex = codex_rows()
    summaries = {task: best_summary(task) for task in tasks}
    active = running_task(tasks, summaries) if include_running else None
    rows = []
    for task in tasks:
        summary = summaries[task]
        baseline = codex.get(task, {})
        codex_reward = baseline.get('raw_reward')
        codex_reward = float(codex_reward) if codex_reward not in (None, '') else None
        row = {
            'task': task,
            'status': 'PENDING',
            'reward': None,
            'failure_reason': None,
            'trial_path': None,
            'script': None,
            'model': None,
            'logs': [],
            'total_seconds': None,
            'preparation_seconds': None,
            'deepseek_requests': None,
            'verifier': None,
            'codex_reward': codex_reward,
            'codex_terminal': baseline.get('agent_terminal') or None,
            'codex_error': baseline.get('error') or None,
        }
        if summary is None:
            if active == task:
                row['status'] = 'RUNNING'
            rows.append(row)
            continue
        art = describe_artifacts(task, summary)
        valid = (
            summary.get('status') == 'SCORED'
            and summary.get('reward') is not None
        )
        row.update({
            'status': 'SCORED' if valid else 'FAILED',
            'reward': summary.get('reward') if valid else None,
            'failure_reason': None if valid else (summary.get('error') or summary.get('terminal') or 'incomplete'),
            'trial_path': summary.get('path'),
            'script': art.get('script'),
            'model': art.get('model'),
            'logs': art.get('logs') or [],
            'verifier': art.get('verifier'),
        })
        timing = art.get('timing') or {}
        row['total_seconds'] = timing.get('total_seconds')
        row['preparation_seconds'] = timing.get('preparation_seconds')
        row['deepseek_requests'] = timing.get('deepseek_requests')
        if row['total_seconds'] is None and art.get('started_at') and art.get('finished_at'):
            try:
                start = datetime.fromisoformat(art['started_at'].replace('Z', '+00:00'))
                end = datetime.fromisoformat(art['finished_at'].replace('Z', '+00:00'))
                row['total_seconds'] = round((end - start).total_seconds(), 3)
            except Exception:
                pass
        rows.append(row)
    scored = [r['reward'] for r in rows if r['status'] == 'SCORED' and r['reward'] is not None]
    codex_values = [r['codex_reward'] for r in rows if r['codex_reward'] is not None]
    report = {
        'generated_at': datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds'),
        'total': len(rows),
        'scored': len(scored),
        'failed': sum(1 for r in rows if r['status'] == 'FAILED'),
        'pending': sum(1 for r in rows if r['status'] == 'PENDING'),
        'running': active,
        'mean_scored': round(sum(scored) / len(scored), 6) if scored else None,
        'mean_scope': 'Only scored tasks; failed/pending excluded',
        'codex_mean_all30': round(sum(codex_values) / len(codex_values), 6) if codex_values else None,
        'codex_scored': len(codex_values),
        'rows': rows,
    }
    return report


def write(report):
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN / 'audit.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    fields = ['task', 'status', 'reward', 'codex_reward', 'failure_reason', 'total_seconds',
              'deepseek_requests', 'script', 'model', 'trial_path']
    with (RUN / 'audit.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in report['rows']:
            w.writerow({key: ('' if row.get(key) is None else row.get(key)) for key in fields})


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--print', action='store_true')
    p.add_argument('--no-run', action='store_true')
    a = p.parse_args()
    report = build(include_running=not a.no_run)
    write(report)
    if a.print:
        print(f"total={report['total']} scored={report['scored']} failed={report['failed']} "
              f"pending={report['pending']} running={report['running']} mean={report['mean_scored']}")
        for row in report['rows']:
            if row['status'] != 'PENDING':
                print(f"{row['task']} {row['status']} reward={row['reward']} "
                      f"codex={row['codex_reward']} seconds={row['total_seconds']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
