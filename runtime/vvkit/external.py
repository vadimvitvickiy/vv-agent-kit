"""One JSON request to a trusted executable explicitly supplied by the host."""
import json
import os
import tempfile

from . import host, process
from .profiles import unique


def run_worker(prompt, model, path, timeout=90):
    request = {"schema": 1, "role": "reviewer", "model": model, "prompt": prompt}
    with tempfile.TemporaryDirectory() as cwd, tempfile.TemporaryDirectory() as home:
        output = process.run([host.external_executable(path)], cwd=cwd, env={"PATH": os.defpath, "HOME": home},
                             prompt=json.dumps(request) + "\n", timeout=timeout)
    reply = json.loads(output, object_pairs_hook=unique)
    if (not isinstance(reply, dict) or set(reply) != {"schema", "model", "result"}
            or type(reply["schema"]) is not int or reply["schema"] != 1
            or reply["model"] != model or not isinstance(reply["result"], dict)):
        raise RuntimeError("invalid external worker response or model mismatch")
    return reply["result"]
