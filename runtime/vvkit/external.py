"""One JSON request to a trusted executable explicitly supplied by the host."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from .profiles import unique


def executable(path):
    if not path or not Path(path).is_absolute() or not Path(path).is_file() or not os.access(path, os.X_OK):
        raise ValueError("external dispatch requires --worker /absolute/path/to/executable")
    return str(path)


def run_worker(prompt, model, path, timeout=90):
    request = {"schema": 1, "role": "reviewer", "model": model, "prompt": prompt}
    with tempfile.TemporaryDirectory() as cwd, tempfile.TemporaryDirectory() as home:
        try:
            proc = subprocess.run([executable(path)], cwd=cwd, env={"PATH": os.defpath, "HOME": home},
                                  input=json.dumps(request) + "\n", text=True, capture_output=True,
                                  timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError("external worker deadline exceeded") from exc
    if proc.returncode:
        raise RuntimeError(f"external worker exited with status {proc.returncode}")
    reply = json.loads(proc.stdout, object_pairs_hook=unique)
    if (not isinstance(reply, dict) or set(reply) != {"schema", "model", "result"}
            or type(reply["schema"]) is not int or reply["schema"] != 1
            or reply["model"] != model or not isinstance(reply["result"], dict)):
        raise RuntimeError("invalid external worker response or model mismatch")
    return reply["result"]
