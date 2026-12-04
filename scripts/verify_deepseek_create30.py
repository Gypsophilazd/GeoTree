"""Final consistency checks for the DeepSeek Create-30 run."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / '.geotree/deepseek-create30'


def main():
    report = json.loads((RUN / 'audit.json').read_text(encoding='utf-8'))
    rows = report['rows']
    problems = []
    modes = {}
    missing_script = []
    missing_model = []
    reward_mismatch = []
    for row in rows:
        verifier = row.get('verifier') or {}
        mode = verifier.get('mode')
        modes[mode] = modes.get(mode, 0) + 1
        if row['status'] != 'SCORED' or not isinstance(row.get('reward'), (int, float)):
            problems.append(f"{row['task']} not scored")
            continue
        if not row.get('script'):
            missing_script.append(row['task'])
        if not row.get('model'):
            missing_model.append(row['task'])
        if verifier.get('reward') is None or abs(verifier['reward'] - row['reward']) > 1e-9:
            reward_mismatch.append((row['task'], row['reward'], verifier.get('reward')))
        if not Path(row['trial_path']).is_dir():
            problems.append(f"{row['task']} trial path missing")
    print('total', report['total'], 'scored', report['scored'], 'failed', report['failed'],
          'pending', report['pending'], 'mean', round(report['mean_scored'], 6))
    print('codex_mean', report['codex_mean_all30'], 'codex_scored', report['codex_scored'])
    print('verifier_modes', modes)
    print('missing_script', len(missing_script), missing_script)
    print('missing_model', len(missing_model), missing_model)
    print('reward_mismatch', reward_mismatch)
    print('problems', problems)
    return 0 if not problems and modes.get('separate') == report['total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
