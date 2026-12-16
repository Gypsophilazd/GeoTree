# Create-30 模糊语义实验（可选）

参考 Pro-CAD 的 `generate_misleading.py` 与 `pipeline.py`。不修改原始数据集，不选这个功能时原建模流程不变。

## 流程
1. 建模 Agent 只拿到扰动题，先检查有没有缺失或冲突的几何数据。
2. 没有问题：直接建模。有问题：向模拟用户提问（每轮最多 3 个）。
3. 模拟用户持有完整原题，只回答被问到的内容；答案必须是原题原文片段并通过审查，否则回“原题未说明”。
4. Agent 确认无误（`ready`）后才建模。最多 5 轮，到上限仍未确认的题不建模。

## 数据
30 道扰动题已冻结在 `.geotree/ambiguity_create30_20261208/`：前 15 题缺参数，后 15 题数值冲突。其中 23 题由 GPT 生成，7 题由 Claude 生成。`private/` 含真值，不要交给建模模型。

## 网页测试
打开 Studio →「模糊语义实验（可选）」→ 选题 →「开始分析题目」。弹窗显示提问和回答，点「开始建模」。澄清用模型默认 Claude 订阅。

## 正式跑分（建模固定 Codex gpt-6.2-sol / high）
在仓库根目录运行。需要先启动 Docker Desktop。

```powershell
$py = 'H:\codex\GeoTree\GeoTree-latest\.geotree\ui-venv\Scripts\python.exe'
```

扰动组（扰动题直接建模）：

```powershell
& $py scripts\ambiguity_create30.py score --output .geotree\ambiguity_create30_20261208 --mode perturbed
```

对 30 题做澄清（默认用 Claude 额度；加 `--provider codex` 改用 Codex）：

```powershell
& $py scripts\ambiguity_create30.py clarify --output .geotree\ambiguity_create30_20261208
```

澄清组（澄清后建模）：

```powershell
& $py scripts\ambiguity_create30.py score --output .geotree\ambiguity_create30_20261208 --mode clarified
```

- 已完成的题自动跳过。Codex 额度耗尽时脚本停下，该题不记分；额度恢复后重新运行同一条命令。
- 结果在 `scores/<mode>/overview.json` 和 `report.csv`；未评分保留 null。
- 查看进度与 token 用量：`& $py scripts\ambiguity_create30.py status --output .geotree\ambiguity_create30_20261208`

## 限制
自动审查不能保证语义无误。原题 56.42 是历史基线（含六题本机复跑），不是同批对照。本结果不是官方成绩。
