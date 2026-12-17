"""Create a standalone, deliberately broken pricing project once."""
import argparse
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
root = parser.parse_args().destination.resolve()
root.mkdir(mode=0o700, parents=True, exist_ok=False)
files = ["pricing.py", "checks.py", "brief.txt"]
for name in files:
    shutil.copyfile(Path(__file__).with_name(name), root / name)
for args in (["init", "-q", "-b", "baseline"], ["add", *files],
             ["commit", "-qm", "Baseline with partial-block pricing defect"]):
    subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null",
                    "-c", "user.name=Parcel fixture",
                    "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                    *args], cwd=root, check=True)
print(root)
