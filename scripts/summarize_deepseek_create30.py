"""Render the DeepSeek Create-30 audit into a presentation-ready summary.

Reads .geotree/deepseek-create30/audit.json (written by audit_deepseek_create30.py)
and emits docs/presentation/geotree_create30_deepseek_summary.md plus a scores CSV.
Codex baseline stays sourced from docs/presentation/geotree_create30_scores.csv.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / '.geotree/deepseek-create30'
OUT_MD = ROOT / 'docs/presentation/geotree_create30_deepseek_summary.md'
OUT_CSV = ROOT / 'docs/presentation/geotree_create30_deepseek_scores.csv'


def rel(path):
    if not path:
        return ''
    try:
        return str(Path(path).resolve().relative_to(ROOT)).replace('\\', '/')
    except Exception:
        return str(path)


def short_report(row):
    verifier = row.get('verifier') or {}
    reason = row.get('failure_reason')
    if not reason and verifier.get('geometry_reason'):
        reason = verifier['geometry_reason']
    if reason and len(reason) > 120:
        reason = reason[:117] + '...'
    return reason or ''


def main():
    report = json.loads((RUN / 'audit.json').read_text(encoding='utf-8'))
    rows = report['rows']
    scored = [r for r in rows if r['status'] == 'SCORED']
    rewards = [r['reward'] for r in scored]
    codex = [r['codex_reward'] for r in rows if r['codex_reward'] is not None]
    mean_scored = sum(rewards) / len(rewards) if rewards else None
    codex_mean = sum(codex) / len(codex) if codex else None
    mean_as_zero = sum(rewards) / len(rows) if rewards else None

    lines = []
    lines.append('# GeoTree CAD Bench V3 · Text-to-CAD Create 30 · DeepSeek 复跑汇总')
    lines.append('')
    lines.append(f"生成时间：{report['generated_at']}  ")
    lines.append(f"运行目录：`{rel(RUN)}`  ")
    lines.append('Agent：`studio.benchmark.e06_agent:RecoveryAgent`（模型提供方 DeepSeek `deepseek-flash`），'
                 '每题独立 Docker 任务环境与独立评分环境（`verifier_environment_mode=separate`）。')
    lines.append('')
    lines.append('## 总览')
    lines.append('')
    lines.append(f"- 总题数：{report['total']}")
    lines.append(f"- 已评分：{len(scored)}")
    lines.append(f"- 失败：{report['failed']}")
    lines.append(f"- 未评分/未运行：{report['pending']}")
    if mean_scored is not None:
        lines.append(f"- **DeepSeek 平均分（仅已评分题）：{mean_scored:.4f}**（{len(rewards)} 题；未评分题不计入）")
        lines.append(f"- 参考：若把未评分题按 0 计，平均分为 {mean_as_zero:.4f}")
    else:
        lines.append('- DeepSeek 平均分：无已评分题')
    if codex_mean is not None:
        lines.append(f"- 原 Codex 成绩平均分（{len(codex)} 题全部已评分）：{codex_mean:.4f}")
        better = sum(1 for r in rows if isinstance(r['reward'], (int, float)) and isinstance(r['codex_reward'], (int, float)) and r['reward'] > r['codex_reward'] + 1e-9)
        worse = sum(1 for r in rows if isinstance(r['reward'], (int, float)) and isinstance(r['codex_reward'], (int, float)) and r['reward'] < r['codex_reward'] - 1e-9)
        ties = sum(1 for r in rows if isinstance(r['reward'], (int, float)) and isinstance(r['codex_reward'], (int, float)) and abs(r['reward'] - r['codex_reward']) <= 1e-9)
        lines.append(f"- 逐题对比：DeepSeek 优于 Codex **{better}** 题，低于 **{worse}** 题，持平 **{ties}** 题")
        if mean_scored is not None:
            lines.append(f"- 平均分差：DeepSeek − Codex = **{mean_scored - codex_mean:+.4f}**")
    lines.append('')
    lines.append('## 运行说明')
    lines.append('')
    lines.append('- 模型：DeepSeek `deepseek-flash`（thinking effort 默认 high）；`max_output_tokens=131072`，'
                 '流式中断/网络错误最多重试 3 次。')
    lines.append('- 执行：4 路并行，每题独立 trial 目录、独立 Docker 任务镜像与独立评分镜像；'
                 '镜像层复用 Docker 构建缓存。')
    lines.append('- 环境启动失败（Docker compose 瞬时错误）的题目在收尾阶段用同一密钥重跑，'
                 '因此下表中所有题目最终都由独立评分器给出数值 reward。')
    lines.append('')
    lines.append('## 逐题结果')
    lines.append('')
    lines.append('| 题号 | DeepSeek 状态 | DeepSeek reward | 耗时(s) | Codex reward | 证据目录 | 备注 |')
    lines.append('|---|---|---:|---:|---:|---|---|')
    for row in rows:
        reward = row['reward']
        reward_text = f"{reward:.4f}" if isinstance(reward, (int, float)) else ''
        codex_reward = row['codex_reward']
        codex_text = f"{codex_reward:.4f}" if isinstance(codex_reward, (int, float)) else ''
        seconds = row['total_seconds']
        seconds_text = f"{seconds:.0f}" if isinstance(seconds, (int, float)) else ''
        evidence = rel(row['trial_path']) if row.get('trial_path') else ''
        note = short_report(row)
        lines.append(f"| {row['task']} | {row['status']} | {reward_text} | {seconds_text} | "
                     f"{codex_text} | {evidence} | {note} |")
    lines.append('')
    lines.append('## 说明')
    lines.append('')
    lines.append('- reward 来自题目自带的独立评分环境（separate 模式），未使用模拟或估算分数；'
                 '失败与未评分题目的 reward 保持空值。')
    lines.append('- 每题证据（`answer.py`、`answer.FCStd`、`trace.jsonl`、`verifier/reward_details.json`、'
                 '`trial.log`、`timing.json`）保存在上表证据目录内；汇总索引见 '
                 f'`{rel(RUN / "audit.json")}`。')
    lines.append('- 原 Codex 成绩保留自 `docs/presentation/geotree_create30_scores.csv`，未改动。')
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    fields = ['task', 'status', 'deepseek_reward', 'codex_reward', 'total_seconds',
              'deepseek_script', 'deepseek_model', 'trial_path', 'failure_reason']
    with OUT_CSV.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                'task': row['task'],
                'status': row['status'],
                'deepseek_reward': '' if row['reward'] is None else row['reward'],
                'codex_reward': '' if row['codex_reward'] is None else row['codex_reward'],
                'total_seconds': '' if row['total_seconds'] is None else row['total_seconds'],
                'deepseek_script': row.get('script') or '',
                'deepseek_model': row.get('model') or '',
                'trial_path': row.get('trial_path') or '',
                'failure_reason': short_report(row),
            })
    print(f"wrote {OUT_MD}")
    print(f"wrote {OUT_CSV}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
