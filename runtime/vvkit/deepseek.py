"""One direct DeepSeek request. The endpoint and credentials are never profile inputs."""
from http.client import HTTPSConnection

from . import chat, host
from .profiles import DIRECT_MODEL


def run_worker(prompt, model, timeout=90):
    if model != DIRECT_MODEL:
        raise ValueError("unsupported DeepSeek route")
    name = model.split("/", 1)[1]
    key = host.deepseek_key()
    return chat.complete(HTTPSConnection("api.deepseek.com", timeout=timeout),
                         "/chat/completions", name, prompt, key, json_mode=True)
