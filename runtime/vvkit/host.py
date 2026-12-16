"""Local worker configuration. Discovery and coordination never load an inference client."""
import os
import shutil
from importlib import import_module
from pathlib import Path

from .profiles import BUILTINS, chat_target, resolve

BUNDLED = Path("/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh")
LIMIT = 1024 * 1024


def child_environment():
    """Keep HTTP worker credentials and repository overrides out of child processes."""
    return {key: value for key, value in os.environ.items()
            if key not in ("VVKIT_CHAT_API_KEY", "DEEPSEEK_API_KEY") and not key.startswith("GIT_")}


def harness_executable():
    path = str(BUNDLED) if BUNDLED.is_file() else shutil.which("dsh")
    if not path:
        raise ValueError("DeepSeek Harness CLI not found")
    return path


def deepseek_key():
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("set DEEPSEEK_API_KEY in the dispatch environment")
    return key


def chat_settings(model):
    host, name = chat_target(model)
    origin = os.environ.get("VVKIT_CHAT_ORIGIN")
    key = os.environ.get("VVKIT_CHAT_API_KEY", "")
    if key and (not key.isascii() or not key.isprintable() or key != key.strip()):
        raise ValueError("invalid VVKIT_CHAT_API_KEY")
    if origin == "https://" + host:
        return True, host, name, key
    if origin == "http://" + host and host.startswith("127.0.0.1:"):
        if key:
            raise ValueError("remove VVKIT_CHAT_API_KEY for local HTTP")
        return False, host, name, ""
    raise ValueError("set VVKIT_CHAT_ORIGIN to the exact approved origin")


def external_executable(path):
    if not path or not Path(path).is_absolute() or not Path(path).is_file() or not os.access(path, os.X_OK):
        raise ValueError("external dispatch requires --worker /absolute/path/to/executable")
    return str(path)


def routes(profiles=BUILTINS):
    """Describe synthetic review routes without opening state or contacting a model."""
    inventory = {}
    for name in sorted(profiles):
        route = resolve(profiles, name)
        runtime = route["runtime"]
        missing = []
        flags = [] if runtime == "fixture" else ["--allow-model"]
        if runtime == "external":
            flags.append("--worker")
        elif runtime in ("codex", "opencode"):
            if not shutil.which(runtime):
                missing.append(runtime)
        elif runtime == "harness":
            try:
                if not os.access(harness_executable(), os.X_OK):
                    missing.append("dsh")
            except ValueError:
                missing.append("dsh")
        elif runtime == "chat":
            try:
                chat_settings(route["model"])
            except ValueError as exc:
                missing.append(str(exc))
        elif runtime == "deepseek":
            try:
                deepseek_key()
            except ValueError:
                missing.append("DEEPSEEK_API_KEY")
        inventory[name] = dict(route, guidance=route.get("guidance", "native"),
                               missing_local=missing, dispatch_flags=flags)
    return dict(schema=1, scope="synthetic-review", profiles=inventory)


def check_route(route, worker_path):
    if route["runtime"] == "external":
        external_executable(worker_path)
    elif worker_path is not None:
        raise ValueError("--worker is only valid for external profiles")
    if route["runtime"] == "harness":
        harness_executable()
    if route["runtime"] == "chat":
        chat_settings(route["model"])
    if route["runtime"] == "deepseek":
        deepseek_key()


def invoke(route, prompt, worker_path):
    runtime = route["runtime"]
    if runtime not in ("codex", "opencode", "harness", "chat", "deepseek", "external"):
        raise ValueError("unsupported worker runtime")
    try:
        adapter = import_module("." + runtime, __package__)
    except ImportError as exc:
        raise RuntimeError(f"cannot load {runtime} adapter") from exc
    if runtime == "external":
        return adapter.run_worker(prompt, route["model"], worker_path)
    return adapter.run_worker(prompt, route["model"])
