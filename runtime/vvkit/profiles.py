"""User-selected worker routes. Profiles cannot configure permissions or commands."""
import json
import re

BUILTINS = {
    "offline": {"runtime": "fixture", "model": None},
    "hybrid": {"runtime": "opencode", "model": "opencode/deepseek-v4.1-flash-free"},
}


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
                or route["runtime"] != "opencode" or not isinstance(route["model"], str)
                or not re.fullmatch(r"[\w.-]+/[\w.-]+", route["model"])):
            raise ValueError("expected opencode runtime and provider/model")
    return profiles
