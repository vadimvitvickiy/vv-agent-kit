"""Use the DeepSeek Harness desktop account through its supported headless CLI."""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from .profiles import HARNESS_MODEL, unique

BUNDLED = Path("/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh")
DISABLED = """
tool-plugin-manager tool-bash tool-pwsh tool-jobs tool-fs tool-fs-search
agent-instructions skill-filesystem tool-skill upstream-skills tool-agent-team
tool-subagent-control tool-subagent tool-subagent-fork tool-workflow tool-todo
tool-goal tool-web web-search-deepseek web-deepseek-api web-fetch-http
mcp-resources session-title-llm llm-retry llm-deepseek
""".split()


def executable():
    path = str(BUNDLED) if BUNDLED.is_file() else shutil.which("dsh")
    if not path:
        raise ValueError("DeepSeek Harness CLI not found")
    return path


def overlay():
    enabled = ("credentials", "authorization", "deepseek-account")
    rows = [f"- id: {name}\n  disabled: false" for name in enabled]
    rows.extend(f"- id: {name}\n  disabled: true" for name in DISABLED)
    rows.append("- id: agent-default-model\n  config:\n    provider: deepseek-account\n"
                "    model: deepseek-flash")
    return "\n".join(rows) + "\n"


def decode(output):
    events = [json.loads(line, object_pairs_hook=unique) for line in output.splitlines() if line]
    if len(events) < 2 or not all(isinstance(e, dict) for e in events):
        raise RuntimeError("invalid Harness stream")
    start, end = events[0], events[-1]
    if (start.get("type") != "session" or not start.get("sessionId")
            or end.get("type") != "final" or end.get("sessionId") != start["sessionId"]
            or not isinstance(end.get("reason"), dict) or end["reason"].get("kind") != "completed"
            or not isinstance(end.get("text"), str)
            or any(e.get("type") not in ("status", "text", "thinking") for e in events[1:-1])):
        raise RuntimeError("unexpected tool, session or incomplete Harness turn")
    return json.loads(end["text"], object_pairs_hook=unique)


def run_worker(prompt, model, timeout=90):
    if model != HARNESS_MODEL:
        raise ValueError("unsupported Harness route")
    with tempfile.TemporaryDirectory() as cwd:
        config = Path(cwd) / "account.yml"
        config.write_text(overlay())
        cmd = [executable(), "headless", "--patch", str(config), "--permission-mode",
               "read-only", "--approval-policy", "never", "--json", "-"]
        try:
            proc = subprocess.run(cmd, input=prompt, cwd=cwd, text=True, capture_output=True,
                                  env={"HOME": str(Path.home()), "PATH": os.defpath}, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError("Harness deadline exceeded") from exc
        if proc.returncode:
            raise RuntimeError(f"Harness exited with status {proc.returncode}")
        return decode(proc.stdout)
