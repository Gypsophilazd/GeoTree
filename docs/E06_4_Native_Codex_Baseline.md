# E06.4 — Same-backbone Create-30 comparison

| System | Backbone | Mean reward / 100 |
|---|---|---:|
| GeoTree (published Create-30 result) | GPT-6.2 Sol / high | **56.416339** |
| Native Codex CLI | GPT-6.2 Sol / high | **49.176200** |

GeoTree is **+7.24 percentage points** relative to Native Codex, with **13 wins / 13 ties / 4 losses** in the published-score comparison. All 30 rows were matched by task ID and task digest.

Native Codex completed the 30-slot evaluation: 29 tasks received an independent verifier score. One subscription-limit rejection was not retried; it has no raw reward and contributes zero only to the aggregate. Native Codex produced 29 valid CAD files and 28 independently replayed successfully. Its observed usage was 23,983,754 tokens across 29 tasks with telemetry, and total Harbor time was 11,983.1 seconds. Cached input and reasoning tokens are not added a second time.

GeoTree's score is reproduced from the [frozen published task scores](https://github.com/Gypsophilazd/GeoTree/blob/6fce089290703db513875552db0d7bd617d85ac2/docs/presentation/geotree_create30_scores.csv). No GeoTree resource figures are attributed to the 56.416339 score here; resource telemetry from the earlier batch cannot establish resource use for this result.

The later [58.674551 updated summary](presentation/geotree_create30_summary.md) uses per-task maxima and does not replace this frozen comparison.

Same backbone and tasks; different harnesses and token budgets. This is a system comparison for the Create subset, not a matched-budget ablation or a result for all of CAD Bench V3.

[Comparison figure](presentation/same_backbone_comparison.svg) · [30-task score table](presentation/same_backbone_paired_scores.csv)
