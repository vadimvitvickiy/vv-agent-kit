"""Read one schema-constrained response from a noninteractive Codex process."""
import json
import tempfile
from pathlib import Path

from . import process
from .profiles import unique

SCHEMA = {
    "type": "object",
    "properties": {"line": {"type": "integer"}, "date": {"type": "string"}},
    "required": ["line", "date"],
    "additionalProperties": False,
}


def decode(output):
    events = [json.loads(line, object_pairs_hook=unique) for line in output.splitlines() if line]
    if not all(isinstance(event, dict) for event in events):
        raise RuntimeError("invalid Codex event")
    types = [event.get("type") for event in events]
    if types[:2] != ["thread.started", "turn.started"] or types[-1:] != ["turn.completed"]:
        raise RuntimeError("expected a complete Codex turn")
    answers = []
    for event in events[2:-1]:
        item = event.get("item")
        if (event.get("type") not in ("item.started", "item.completed")
                or not isinstance(item, dict) or item.get("type") not in ("reasoning", "agent_message")):
            raise RuntimeError("unexpected Codex event or tool use")
        if event["type"] == "item.completed" and item["type"] == "agent_message":
            answers.append(item.get("text"))
    if len(answers) != 1 or not isinstance(answers[0], str):
        raise RuntimeError("expected a single Codex answer")
    return json.loads(answers[0], object_pairs_hook=unique)


def run_worker(prompt, model, timeout=90):
    with tempfile.TemporaryDirectory() as workspace:
        schema = Path(workspace) / "answer.json"
        schema.write_text(json.dumps(SCHEMA))
        command = [
            "codex", "-a", "never", "exec", "--ignore-user-config", "--ephemeral",
            "--sandbox", "read-only", "--skip-git-repo-check", "--json",
            "--disable", "shell_tool", "--disable", "apps", "--disable", "plugins",
            "--disable", "hooks", "--disable", "multi_agent", "-c", 'web_search="disabled"',
            "--model", model.removeprefix("openai/"), "--output-schema", str(schema), "-",
        ]
        return decode(process.run(command, cwd=workspace, prompt=prompt, timeout=timeout))
