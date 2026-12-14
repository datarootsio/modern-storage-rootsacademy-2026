"""Small helpers shared by every notebook in the workshop.

Imported as `from northtrail import lake_path, local_data, read_delta, ...`.
`uv sync` installs this folder into the project's .venv, so the import works
from any notebook folder.

Nothing in here is part of what the workshop teaches. It exists so that
"where is the repo on this laptop?" and "list a folder" aren't re-written in
every notebook. Read it if you're curious; it's short.
"""

import os
import shutil
from pathlib import Path


def _repo_root():
    """The workshop folder, found by walking up from wherever the notebook runs."""
    here = Path.cwd().resolve()
    for folder in [here, *here.parents]:
        if (folder / "data" / "output").is_dir():
            return folder
    raise FileNotFoundError(
        "Could not find the workshop's data/output folder. "
        "Open this notebook from inside the workshop repo."
    )


def local_data(*parts):
    """Path to the source files shipped with the repo: local_data('ex1_raw')."""
    return _repo_root().joinpath("data", "output", *parts).as_posix()


def lake_path(*parts):
    """Path inside your lake: lake_path('bronze', 'orders').

    The lake is just the `lake/` folder in the repo. In production this would be
    s3://..., abfss://... or gs://... instead; DuckDB and deltalake accept those
    paths the same way, so nothing else in the notebooks would change.
    """
    lake = _repo_root() / "lake"
    lake.mkdir(exist_ok=True)
    return lake.joinpath(*parts).as_posix()


def where_am_i():
    """One line for the top of a notebook, so everyone can see where their lake is."""
    return f"Your lake is the folder {lake_path()}"


def read_delta(location, version=None):
    """Open a Delta table so DuckDB can query it, optionally as of an older version.

        bronze = read_delta(BRONZE)
        con.sql("SELECT count(*) FROM bronze")

    DuckDB finds the Python variable by name. The result is a snapshot of the table
    at the moment you call this, so call it again after writing to the table.
    """
    from deltalake import DeltaTable

    return DeltaTable(location, version=version).to_pyarrow_dataset()


def ls(target):
    """List a folder in the lake, folders marked with a trailing /."""
    entries = []
    for entry in sorted(os.scandir(target), key=lambda e: e.name):
        if entry.is_dir():
            entries.append(f"{entry.name}/")
        else:
            entries.append(f"{entry.name}  ({entry.stat().st_size} bytes)")
    return entries


def remove(*targets):
    """Delete folders in the lake, so an exercise can start from a known state.

    Re-running a notebook otherwise keeps the previous run's commit history, which
    makes the version numbers in the exercise text wrong.
    """
    for target in targets:
        shutil.rmtree(target, ignore_errors=True)
