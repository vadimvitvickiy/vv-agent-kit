"""User-selected worker routes. Profiles cannot configure permissions or commands."""
import json
import re

BUILTINS = {
    "offline": {"runtime": "fixture", "model": None},
    "codex": {"runtime": "codex", "model": "openai/gpt-6-sol"},
    "hybrid": {"runtime": "opencode", "model": "opencode/deepseek-v4.1-flash-free"},
}


class RateLimited(RuntimeError):
    def __init__(self, retry_ms):
        self.retry_ms = retry_ms if type(retry_ms) is int and retry_ms >= 0 else None
        delay = "" if self.retry_ms is None else f", retry after {self.retry_ms} ms"
        super().__init__("Provider rate limit (429)" + delay)


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def parse(text):
    profiles = json.loads(text, object_pairs_hook=unique)
    if not isinstance(profiles, dict):
        raise ValueError("expected a JSON object of named profiles")
    for name, route in profiles.items():
        if name in BUILTINS or not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
            raise ValueError("invalid or reserved profile name")
        if (not isinstance(route, dict) or set(route) != {"runtime", "model"}
                or route["runtime"] not in ("opencode", "codex") or not isinstance(route["model"], str)
                or not re.fullmatch(r"\w[\w.-]*/\w[\w.-]*", route["model"])):
            raise ValueError("expected supported runtime and provider/model")
        if route["runtime"] == "codex" and not route["model"].startswith("openai/"):
            raise ValueError("Codex requires an openai/model route")
    return profiles
