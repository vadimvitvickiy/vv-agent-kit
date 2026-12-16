"""User-selected worker routes. Profiles cannot configure permissions or commands."""
import json
import re

GUIDANCE = ("native", "minimal", "guided", "structured")

HARNESS_MODEL = "deepseek-account/deepseek-flash"
DIRECT_MODEL = "deepseek/deepseek-flash"

BUILTINS = {
    "harness": {"runtime": "harness", "model": HARNESS_MODEL},
    "deepseek": {"runtime": "deepseek", "model": DIRECT_MODEL},
    "offline": {"runtime": "fixture", "model": None},
    "codex": {"runtime": "codex", "model": "openai/gpt-6-sol"},
    "hybrid": {"runtime": "opencode", "model": "opencode/deepseek-v4.1-flash-free"},
}


class RateLimited(RuntimeError):
    def __init__(self, retry_ms):
        self.retry_ms = retry_ms if type(retry_ms) is int and 0 <= retry_ms < 2**63 else None
        delay = "" if self.retry_ms is None else f", retry after {self.retry_ms} ms"
        super().__init__("Provider rate limit (429)" + delay)


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def chat_target(model):
    if not isinstance(model, str):
        raise ValueError("expected chat host/model")
    host, _, name = model.partition("/")
    domain, sep, port = host.partition(":")
    if (len(domain) > 253 or any(not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                                 for label in domain.split("."))
            or (sep and (not re.fullmatch(r"[1-9][0-9]{0,4}", port) or int(port) > 65535))
            or any(not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.:+-]*", part)
                   for part in name.split("/"))):
        raise ValueError("expected chat host[:port]/model")
    return host, name


def validate(route):
    if (not isinstance(route, dict) or not {"runtime", "model"} <= route.keys()
            or route.keys() - {"runtime", "model", "guidance"}
            or route.get("guidance", "native") not in GUIDANCE):
        raise ValueError("expected runtime, model and optional guidance level")
    if route["runtime"] == "fixture" and route["model"] is None:
        return
    if route["runtime"] == "chat":
        chat_target(route["model"])
        return
    if route["runtime"] == "external":
        if (not isinstance(route["model"], str)
                or not re.fullmatch(r"[\w.-]+/[^\s\x00-\x1f]+", route["model"])):
            raise ValueError("expected external provider/model")
        return
    if route["runtime"] == "harness":
        if route["model"] != HARNESS_MODEL:
            raise ValueError("unsupported Harness model")
        return
    if route["runtime"] == "deepseek":
        if route["model"] != DIRECT_MODEL:
            raise ValueError("unsupported DeepSeek model")
        return
    if (route["runtime"] not in ("opencode", "codex") or not isinstance(route["model"], str)
            or not re.fullmatch(r"\w[\w.-]*/\w[\w.-]*", route["model"])):
        raise ValueError("expected supported runtime and provider/model")
    if route["runtime"] == "codex" and not route["model"].startswith("openai/"):
        raise ValueError("Codex requires an openai/model route")


def resolve(profiles, name):
    if name not in profiles:
        raise ValueError("unknown profile")
    route = profiles[name]
    validate(route)
    if route["runtime"] == "fixture" and name != "offline":
        raise ValueError("fixture execution is reserved for offline reviews")
    return route


def parse(text):
    profiles = json.loads(text, object_pairs_hook=unique)
    if not isinstance(profiles, dict):
        raise ValueError("expected a JSON object of named profiles")
    for name in profiles:
        if name in BUILTINS or not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
            raise ValueError("invalid or reserved profile name")
        resolve(profiles, name)
    return profiles
