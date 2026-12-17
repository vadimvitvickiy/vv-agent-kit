#!/usr/bin/env python3
"""Build a standalone vvkit Python archive from the runtime sources."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runtime.vvkit.guides import collect


MODULES = (
    "__main__", "briefs", "chat", "checks", "codex", "coordination", "deepseek", "external",
    "diagnostics", "guides", "harness", "host", "local", "opencode", "process", "profiles", "review", "rules",
    "delivery", "edit", "loop", "scope", "tasks", "work",
)


def build(destination):
    entries = {
        "__main__.py": b"from vvkit.__main__ import main\nraise SystemExit(main())\n",
        "vvkit/__init__.py": b"",
        "guides.json": json.dumps(collect(ROOT), sort_keys=True).encode(),
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
    }
    for module in MODULES:
        name = f"vvkit/{module}.py"
        entries[name] = (ROOT / "runtime" / name).read_bytes()
    # Fixed timestamps make independent builds of the same sources comparable.
    with ZipFile(destination, "x") as archive:
        for name, content in entries.items():
            archive.writestr(ZipInfo(name), content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new .pyz file")
    args = parser.parse_args()
    try:
        build(args.destination)
    except OSError as error:
        parser.error(str(error))
