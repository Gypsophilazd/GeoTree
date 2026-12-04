# GeoTree Studio

[简体中文](README.zh-CN.md)

GeoTree is a task-grounded verification and bounded-repair harness for parametric CAD agents, built with FreeCAD and Harbor. Studio lets you generate CAD from text, inspect geometric features, and replay completed builds. The bundled repair demo checks an allowed parameter edit in isolation; it is not a general CAD repair engine.

## Quick start

Use Ubuntu, or WSL2 Ubuntu with Docker Desktop's Linux container integration. Install Python 3.12, uv, and Docker. From the repository root:

```bash
bash scripts/setup-linux.sh
docker build -f docker/smoke.Dockerfile -t geotree/freecad:1.1.0 .
bash scripts/studio-smoke.sh
bash scripts/studio-start.sh
```

Open <http://127.0.0.1:18961/>. For remote Linux, forward the loopback port with `ssh -N -L 127.0.0.1:18765:127.0.0.1:18961 YOUR_SSH_HOST`. The optional Windows double-click launcher assumes its original checkout paths; fresh clones should use the steps above and the [Windows setup guide](docs/windows-setup.md).

The smoke test checks Mock transport and uses real FreeCAD to build, measure, repair, and replay a synthetic part. No model account or benchmark data is needed. Run `bash scripts/smoke-python.sh` for Python regressions.

### Optional live providers

- **Codex:** use your own Windows CLI login. Set `GEOTREE_STUDIO_URL` to the Studio URL reachable from Windows and run `py -3.13 bridge/windows/studio_bridge.py`. Credentials stay on the host.
- **DeepSeek:** supply your own key and enable live use only when intended. Set `DEEPSEEK_API_KEY` and `GEOTREE_DEEPSEEK_APPROVED=1` in the backend environment before starting Studio. Do not commit credentials.

Feature playback reconstructs intermediate features after a build; it is not a live geometry feed or the benchmark verifier.

## CAD Bench V3 Create-30

Mean continuous reward out of 100 over the 30 Create tasks, not pass rate or a full 100-task leaderboard result.

| Result | Mean reward | Scope |
| --- | ---: | --- |
| GeoTree updated summary | **58.674551** | Per-task best across previously published results and collaborator reruns, not one independent 30-task run. [Update notes](docs/presentation/geotree_update_2026-12-05.md) · [Scores](docs/presentation/geotree_create30_scores.csv) |
| GeoTree GPT-6.2 Sol/high rerun snapshot | **56.416339** | Earlier published snapshot used in the [same-backbone comparison](docs/E06_4_Native_Codex_Baseline.md). |
| Native Codex GPT-6.2 Sol/high | **49.176200** | Same tasks, different harness and token budget. 29 independent scores; one quota rejection contributes zero only to the aggregate. [Task pairs](docs/presentation/same_backbone_paired_scores.csv) |
| GeoTree original E06.2 batch | **44.885018** | [Original report and resource metrics](docs/E06_2_GeoTree_Create30_Benchmark.md) · [28 original FreeCAD files](docs/presentation/create30-original-fcstd/) |
| GeoTree with DeepSeek | **17.645391** | Separately reported run with a different model and protocol. [DeepSeek summary](docs/presentation/geotree_create30_deepseek_summary.md) |

Historical resource metrics and downloadable original CAD files belong to the original batch, not the later reruns. The per-task best summary is not a one-attempt baseline comparison.

## Repository map

[Core harness](src/geotree/) · [Studio](studio/) · [Windows bridge](bridge/windows/) · [Synthetic CAD demos](examples/demo/) · [Architecture](docs/presentation/architecture.svg)
