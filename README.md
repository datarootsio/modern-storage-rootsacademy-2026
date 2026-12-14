# NorthTrail Lakehouse Workshop

A hands-on, 4-hour workshop on modern data storage architectures, for data engineers who know
Python and SQL but haven't worked with lakes, warehouses or lakehouses.

Everything runs on one continuous story: **NorthTrail**, a small outdoor-gear shop whose daily order
and clickstream exports you're responsible for. Five exercises, each one another day in the life of
that pipeline. You hit every problem before anyone names the concept that solves it.

| | Exercise | Time |
|---|---|---|
| 1 | Last week's revenue — lake vs warehouse | 25 min |
| 2 | Fix yesterday's orders — file format, table format, catalog | 35 min |
| 3 | How locked in are we? — open table formats | 15 min |
| 4 | The daily revenue pipeline — Bronze/Silver/Gold, schema change, incident recovery | 75 min |
| 5 | Capstone — make the call and defend it | 30 min |

---

## Participants — start here

Do this the day before the workshop. It takes about five minutes and downloads a few hundred MB,
which is a lot nicer at home than on conference wifi with twenty other people.

Everything runs on your laptop, in this folder. There's no Docker, no cloud account, no Java and
no credentials, and you don't need admin rights.

### 1. Install the two prerequisites

| | What | How |
|---|---|---|
| 1 | [Visual Studio Code](https://code.visualstudio.com/) with the **Python** and **Jupyter** extensions | Install the extensions from the Extensions panel; both are by Microsoft |
| 2 | [uv](https://docs.astral.sh/uv/getting-started/installation/), the Python package manager | **macOS/Linux:** `curl -LsSf https://astral.sh/uv/install.sh \| sh`<br>**Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` |

You don't need to install Python yourself: uv fetches the right version (3.12) for this
project.

### 2. Get the repo and install everything

```bash
git clone <this-repo-url>
cd modern-storage-rootsacademy-2026
uv sync
```

`uv sync` creates a `.venv/` folder in the repo with everything the workshop uses, at the exact
versions in `uv.lock`.

### 3. Run the setup check

Open the repo folder in VS Code (`code .`, or File → Open Folder). Open
[notebooks/00_setup_check.ipynb](notebooks/00_setup_check.ipynb) and click **Run All**.

When VS Code asks for a kernel, choose **Python Environments → .venv**. It ends in ✅ when
you're ready.

### 4. Start Exercise 1

Read [Exercise 1's README](exercises/01_lake_vs_warehouse/), then work through its
`exercise.ipynb`.

---

### If something goes wrong

| What you see | Fix |
|---|---|
| `uv: command not found` right after installing | Open a new terminal (or restart VS Code) so it picks up the new `PATH` |
| `ModuleNotFoundError: No module named 'duckdb'` or `'northtrail'` | The notebook is on the wrong kernel. Click the kernel name (top right) and pick the `.venv` in this repo. If there's no `.venv`, run `uv sync` first |
| `uv sync` fails downloading packages | A corporate proxy or VPN is in the way. Try it off the VPN, or tell your facilitator before the session |
| An exercise's numbers don't match the text after you've been experimenting | Re-run the notebook from the top: each one resets its own tables. Or delete the `lake/` folder to start completely fresh |

Each exercise has a fully worked `solution/` beside it. Use it when you're stuck — but give the
problem a real go first, because the exercises are built around what you discover by getting stuck.

**When something fails, that's usually the exercise.** Slow down rather than working around it.

---

## What's in here

```
exercises/01…05/          one folder per exercise: README.md, exercise.ipynb, solution/
notebooks/                00_setup_check.ipynb
src/northtrail/           small helpers the notebooks share (paths, folder listing)
data/output/              the NorthTrail dataset the exercises read
lake/                     your lake: everything the notebooks write (created on first run, gitignored)
pyproject.toml, uv.lock   Python dependencies, locked
```

**`data/output/` is committed on purpose.** The synthetic NorthTrail data is deterministic and
tiny (280 KB), so it ships with the repo and there is nothing to generate.

## The stack, and why it's this small

| | |
|---|---|
| [DuckDB](https://duckdb.org/) | The SQL engine for every exercise. It runs in-process, so there's no server to start |
| [deltalake](https://delta-io.github.io/delta-rs/) | The Delta Lake table format: writes, `update`, `delete`, `merge`, history, time travel and `restore` |
| A folder on your disk | The lake |

In production the lake is object storage (S3, Azure Data Lake, Google Cloud Storage), and the
engine is often Spark, Databricks, Trino or Snowflake. None of that changes what the exercises
teach. The Delta log, the catalog, schema evolution, time travel and `MERGE` are the same ideas
whichever engine drives them, and DuckDB and `deltalake` both accept `s3://` and `abfss://`
paths. The only difference would be the path prefix and some credentials.
