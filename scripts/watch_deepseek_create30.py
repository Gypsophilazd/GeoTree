"""Block until the DeepSeek Create-30 batch makes progress or exits.

Progress = report.csv rewritten or a new summary.json appears. Exits:
0 progress, 2 timeout, 3 batch process gone, 4 report missing.
"""
import argparse
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / '.geotree/deepseek-create30'


def snapshot():
    report = RUN / 'report.csv'
    stat = report.stat() if report.is_file() else None
    summaries = sorted(str(p) for p in RUN.glob('*/*/summary.json'))
    return {
        'report_mtime': stat.st_mtime if stat else None,
        'report_size': stat.st_size if stat else None,
        'summaries': summaries,
    }


def alive(pid):
    """Query-only liveness check (never sends a signal: os.kill on Windows terminates)."""
    if pid <= 0:
        return True
    if os.name != 'nt':
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    import ctypes
    from ctypes import wintypes

    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    STILL_ACTIVE = 259
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return False
    try:
        code = wintypes.DWORD()
        if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
            return False
        return code.value == STILL_ACTIVE
    finally:
        kernel32.CloseHandle(handle)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pid', type=int, default=0)
    p.add_argument('--timeout', type=float, default=3600)
    p.add_argument('--interval', type=float, default=20)
    a = p.parse_args()
    start = time.monotonic()
    first = snapshot()
    if first['report_mtime'] is None:
        print(json.dumps({'event': 'no_report'}))
        return 4
    while True:
        elapsed = time.monotonic() - start
        if elapsed >= a.timeout:
            print(json.dumps({'event': 'timeout', 'elapsed': round(elapsed, 1)}))
            return 2
        if not alive(a.pid):
            print(json.dumps({'event': 'process_gone', 'elapsed': round(elapsed, 1)}))
            return 3
        current = snapshot()
        if (current['report_mtime'] != first['report_mtime']
                or current['summaries'] != first['summaries']):
            print(json.dumps({
                'event': 'progress',
                'elapsed': round(elapsed, 1),
                'report_mtime': current['report_mtime'],
                'summaries': len(current['summaries']),
                'new': sorted(set(current['summaries']) - set(first['summaries'])),
            }))
            return 0
        time.sleep(a.interval)


if __name__ == '__main__':
    raise SystemExit(main())
