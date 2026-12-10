# Linux AI Systems Lab

[![CI](https://github.com/Usamaniaz219/linux_ai_systems_lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Usamaniaz219/linux_ai_systems_lab/actions/workflows/ci.yml)

Seven hands-on Linux incident labs for engineers who run AI/ML services: inference APIs, training jobs, RAG pipelines and background workers. Each lab recreates one production problem on purpose, then works through it the same way: **reproduce → collect evidence → find the root cause → fix → verify.**

| # | Lab | The incident | Tools practiced | Recorded run |
|---|---|---|---|---|
| 01 | [High CPU](01-high-cpu.ipynb) | A runaway process pins a core and the app slows down | `ps`, `top`, `pgrep`, `kill`, `uptime`, `nproc` | ✅ |
| 02 | [High RAM usage](02-high-ram-usage.ipynb) | A worker's memory keeps growing until the machine struggles | `free`, `ps`, `watch`, `kill` | — |
| 03 | [Disk full](03-disk-full.ipynb) | The filesystem hits 100% and writes start failing | `df`, `du`, `find`, `lsof`, `truncate`, `systemctl` | ✅ |
| 04 | [Find a missing PID](04-find-a-missing-pid.ipynb) | A service is clearly running but you can't find its process | `ps`, `pgrep`, `pstree`, `ss`, `lsof`, `systemctl`, `journalctl` | — |
| 05 | [Process refuses to terminate](05-process-refuses-to-terminate.ipynb) | A model worker ignores `kill`; diagnose why before escalating signals | `kill` and signals, `ps` states, `pstree`, `lsof`, `ss`, `nohup` | Partial |
| 06 | [System slowdown](06-system-slowdown.ipynb) | The whole machine feels slow and you have to find out why | `uptime` load averages, `top`, `ps`, `free` | ✅ |
| 07 | [Service won't start](07-service-not-starting.ipynb) | A `systemd` unit fails at startup | `systemctl`, `journalctl`, `ss`, `df`, `free` | — |

"Recorded run" means the committed notebook includes the command output from a real session; the others are complete guides with the commands to run.

Lab 05 uses [`stubborn_model.py`](stubborn_model.py), a stand-in inference worker that ignores `SIGTERM`.

## Running the labs

- **Linux only.** On Windows, use WSL 2. The labs run shell commands from Jupyter cells with `!`.
- Use a **disposable VM or WSL instance**, not a shared server. The labs deliberately load the CPU, allocate memory, fill disk space, and (lab 07) create and restart a `systemd` service with `sudo`.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install jupyterlab
jupyter lab
```

## Checks

CI checks the repository on every push and pull request. It never runs the labs themselves, since they load the CPU, fill the disk and use `sudo`. It verifies that:

- every notebook is valid against the Jupyter notebook schema
- the lab table above lists every notebook, its links resolve, and the "Recorded run" column matches which notebooks have saved output
- `stubborn_model.py` survives `SIGTERM` and stops on `SIGKILL`, as lab 05 expects
- the Python code in the script and notebooks passes ruff

To run the same checks locally:

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

## License

[MIT](LICENSE)
