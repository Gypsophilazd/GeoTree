"""Explain the DeepSeek Create-30 score distribution from verifier evidence."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / '.geotree/deepseek-create30'


def trial_json(row):
    trial = Path(row['trial_path'])
    out = {}
    for path in trial.glob('jobs/*/*/result.json'):
        out['result'] = json.loads(path.read_text(encoding='utf-8'))
    for path in trial.glob('jobs/*/*/agent/trace.jsonl'):
        events = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
        terminal = [e for e in events if e.get('event') == 'terminal']
        if terminal:
            out['terminal'] = terminal[-1]['data']
    for path in trial.glob('jobs/*/*/verifier/reward_details.json'):
        out['details'] = json.loads(path.read_text(encoding='utf-8'))
    return out


def main():
    report = json.loads((RUN / 'audit.json').read_text(encoding='utf-8'))
    cats = {}
    rows = []
    for row in report['rows']:
        extra = trial_json(row)
        details = extra.get('details') or {}
        geo_reason = details.get('geometry_similarity_reason') or details.get('reason') or ''
        terminal = (extra.get('terminal') or {}).get('status')
        cad_runs = (extra.get('terminal') or {}).get('cad_runs')
        decisions = (extra.get('terminal') or {}).get('decisions')
        if 'did not produce' in geo_reason:
            cat = 'missing_fcstd'
        elif 'solids' in geo_reason:
            cat = 'multi_solid'
        elif 'face count differs' in geo_reason:
            cat = 'face_gate'
        elif 'vertex count differs' in geo_reason:
            cat = 'vertex_gate'
        elif row['reward'] is not None and row['reward'] >= 0.9:
            cat = 'high'
        elif row['reward'] is not None and row['reward'] > 0:
            cat = 'partial'
        else:
            cat = 'other_zero'
        cats[cat] = cats.get(cat, 0) + 1
        rows.append((row['task'], row['reward'], terminal, cad_runs, decisions,
                     details.get('cad_spec_consistency'), cat))
    for name in sorted(cats):
        print(f'{name}: {cats[name]}')
    print()
    print('task reward terminal cad_runs decisions spec cat')
    for r in sorted(rows, key=lambda x: (x[1] or 0)):
        spec = r[5]
        print(f'{r[0]} {r[1] if r[1] is not None else "":.4f} {r[2]} {r[3]} {r[4]} '
              f'{spec if spec is not None else ""} {r[6]}')
    reward_sum = sum(r[1] for r in rows if r[1] is not None)
    print('sum', round(reward_sum, 6), 'scored', len(rows))
    spec_vals = [r[5] for r in rows if isinstance(r[5], (int, float))]
    print('spec>=0.7', sum(1 for v in spec_vals if v >= 0.7), 'of', len(spec_vals))
    print('geo_zero_but_spec_high', sum(1 for r in rows if r[1] == 0 and isinstance(r[5], (int, float)) and r[5] >= 0.7))


if __name__ == '__main__':
    main()
