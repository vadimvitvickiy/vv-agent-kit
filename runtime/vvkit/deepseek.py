"""One direct DeepSeek request. The endpoint and credentials are never profile inputs."""
import json
import os
from http.client import HTTPException, HTTPSConnection

from .profiles import DIRECT_MODEL, RateLimited, unique

LIMIT = 1024 * 1024


def api_key():
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("set DEEPSEEK_API_KEY in the dispatch environment")
    return key


def run_worker(prompt, model, timeout=90):
    if model != DIRECT_MODEL:
        raise ValueError("unsupported DeepSeek route")
    name = model.split("/", 1)[1]
    body = json.dumps({"model": name, "messages": [{"role": "user", "content": prompt}],
                       "response_format": {"type": "json_object"}, "stream": False})
    headers = {"Authorization": "Bearer " + api_key(), "Content-Type": "application/json"}
    conn = HTTPSConnection("api.deepseek.com", timeout=timeout)
    try:
        conn.request("POST", "/chat/completions", body=body, headers=headers)
        response = conn.getresponse()
        if response.status == 429:
            delay = response.getheader("Retry-After")
            seconds = int(delay) if delay and delay.isdecimal() and len(delay) <= 9 else None
            raise RateLimited(None if seconds is None else seconds * 1000)
        if response.status != 200:
            raise RuntimeError(f"DeepSeek HTTP {response.status}")
        raw = response.read(LIMIT + 1)
    except HTTPException as exc:
        raise RuntimeError("invalid DeepSeek HTTP response") from exc
    finally:
        conn.close()
    if len(raw) > LIMIT:
        raise RuntimeError("DeepSeek response too large")
    try:
        reply = json.loads(raw, object_pairs_hook=unique)
        choices = reply["choices"]
        if reply["model"] != name or not isinstance(choices, list) or len(choices) != 1:
            raise RuntimeError("unexpected DeepSeek model or choices")
        choice = choices[0]
        message = choice["message"]
        if (choice["finish_reason"] != "stop" or message["role"] != "assistant"
                or message.get("tool_calls") or message.get("function_call")
                or not isinstance(message["content"], str)):
            raise RuntimeError("expected one complete text answer")
        return json.loads(message["content"], object_pairs_hook=unique)
    except (KeyError, TypeError, RecursionError) as exc:
        raise RuntimeError("invalid DeepSeek response") from exc
