"""Parallel DeepSeek Create-30 runner (default 2 lanes).

Each lane runs the unmodified execute() (own trial dir, own Docker task and
verifier environments); report.csv is rebuilt under a lock after every task.
"""
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_deepseek_create30 as base

LOCK = threading.Lock()


def run_task(task, out):
    path = base.DATASET / task
    if not (path / 'instruction.md').is_file() or not (path / 'task.toml').is_file():
        raise FileNotFoundError(f'Missing task: {task}')
    print('START', task, flush=True)
    row = base.execute(path, 'create', None, out, base.HARBOR, 'deepseek', use_prior=False)
    print(json.dumps(row, ensure_ascii=False), flush=True)
    with LOCK:
        base.write_report(out, base.task_ids())
    return row


def main():
    workers = max(1, int(os.getenv('CREATE30_WORKERS', '2')))
    out, tasks = base.prepare()
    records = base.write_report(out, tasks)
    pending = [task for task in tasks if not (task in records and records[task]['eligible'])]
    print(f'PENDING {len(pending)} workers={workers}', flush=True)
    failures = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_task, task, out): task for task in pending}
        for future in as_completed(futures):
            task = futures[future]
            try:
                row = future.result()
            except Exception as exc:
                print('ERROR', task, repr(exc), flush=True)
                row = {'error': str(exc)}
            with LOCK:
                base.write_report(out, tasks)
            if row.get('error'):
                failures += 1
                print(f"Task failed ({row['error']}); consecutive={failures}", flush=True)
            else:
                failures = 0
    base.write_report(out, tasks)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
