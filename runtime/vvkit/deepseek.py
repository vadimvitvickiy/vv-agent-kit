"""One direct DeepSeek request. The endpoint and credentials are never profile inputs."""
import os
from http.client import HTTPSConnection

from . import chat
from .profiles import DIRECT_MODEL


def api_key():
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("set DEEPSEEK_API_KEY in the dispatch environment")
    return key


def run_worker(prompt, model, timeout=90):
    if model != DIRECT_MODEL:
        raise ValueError("unsupported DeepSeek route")
    name = model.split("/", 1)[1]
    key = api_key()
    return chat.complete(HTTPSConnection("api.deepseek.com", timeout=timeout),
                         "/chat/completions", name, prompt, key, json_mode=True)
