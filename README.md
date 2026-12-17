# Traffic signal control with SUMO and Dueling Double DQN

When does a learned policy reduce waiting compared with a fixed timer or a demand-actuated signal? This project models one four-way intersection. It includes a [SUMO environment](env/traffic_env.py), a [PyTorch agent](agent/dqn.py) and [baseline measurements](baselines/metrics.py).

## Reading the results

The [experiment report](REPORT.md) records lower mean waiting totals for the learned policy in three single-fleet scenarios. In the mixed fleet, the historical table favours the actuated controller. That comparison needs a rerun. The older evaluator sampled the agent after decisions and the baselines after every simulation step. These intervals can differ during signal changes.

The corrected [mixed-fleet evaluator](evaluate_hetero.py) samples all controllers after each simulation step. The waiting metric averages the sum of incoming-lane waiting times over time. It does not measure the average delay per completed trip. Run `make phase7` after building the image to regenerate the comparison. CSVs and checkpoints are generated locally.

## How to run

### 1. Training and evaluation (SUMO + PyTorch, in Docker)

The only prerequisite is Docker Desktop, running (`docker ps` should succeed). SUMO and Python run inside the container.

```powershell
# Windows (PowerShell)
.\run.ps1 all          # build image, verify SUMO, tests, baselines, train, evaluate, ablation
```

```bash
# Linux / macOS
make all
```

Single steps, in order: `build`, `verify`, `test`, `baselines`, `train`, `evaluate`, `phase7` (for example `.\run.ps1 evaluate` or `make evaluate`). Results go to `results/logs/` (CSVs) and `results/plots/` (charts), and model checkpoints go to `agent/models/`. See [README_BUILD.md](README_BUILD.md) for tuning options and [REPORT.md](REPORT.md) for the results.

### 2. 3D web view (`ui3d/`)

Needs Node.js 18 or newer.

```bash
cd ui3d
npm install
npm run dev        # open http://localhost:5173
npm run build      # writes ui3d/dist/index.html, a single file you can open from disk
```

Controls, keyboard shortcuts and what the view shows are in [ui3d/README.md](ui3d/README.md).

Presenting the project? See [PRESENTATION.md](PRESENTATION.md) for a talk outline, demo steps and likely questions.

## Inspect the implementation

- [Reward calculation](env/reward.py) combines changes in waiting time, switching costs and queue penalties.
- [Signal transition tests](tests/test_signal_transitions.py) cover the controller's timing logic.
- [Checkpoint tests](tests/test_checkpoint_integrity.py) exercise model persistence.
- [Early design notes](DESIGN_NOTES.md) preserve the initial plan. The current run commands are in the [Makefile](Makefile).
