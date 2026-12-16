"""Single-turn chat completions. Bind the model namespace to the trusted origin."""
import json
import os
from http.client import HTTPConnection, HTTPException, HTTPSConnection

from .process import LIMIT
from .profiles import RateLimited, chat_target, unique


def settings(model):
    host, name = chat_target(model)
    origin = os.environ.get("VVKIT_CHAT_ORIGIN")
    key = os.environ.get("VVKIT_CHAT_API_KEY", "")
    if key and (not key.isascii() or not key.isprintable() or key != key.strip()):
        raise ValueError("invalid VVKIT_CHAT_API_KEY")
    if origin == "https://" + host:
        return HTTPSConnection, host, name, key
    if origin == "http://" + host and host.startswith("127.0.0.1:"):
        if key:
            raise ValueError("remove VVKIT_CHAT_API_KEY for local HTTP")
        return HTTPConnection, host, name, ""
    raise ValueError("set VVKIT_CHAT_ORIGIN to the exact approved origin")


def run_worker(prompt, model, timeout=90):
    connection, host, name, key = settings(model)
    return complete(connection(host, timeout=timeout), "/v1/chat/completions", name, prompt, key)


def complete(conn, path, name, prompt, key, *, json_mode=False):
    body = dict(model=name, messages=[dict(role="user", content=prompt)], stream=False)
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    try:
        conn.request("POST", path, body=json.dumps(body), headers=headers)
        response = conn.getresponse()
        if response.status == 429:
            delay = response.getheader("Retry-After")
            seconds = int(delay) if delay and delay.isdecimal() and len(delay) <= 9 else None
            raise RateLimited(None if seconds is None else seconds * 1000)
        if response.status != 200:
            raise RuntimeError(f"chat HTTP {response.status}")
        raw = response.read(LIMIT + 1)
    except HTTPException as exc:
        raise RuntimeError("invalid chat HTTP response") from exc
    finally:
        conn.close()
    if len(raw) > LIMIT:
        raise RuntimeError("chat response too large")
    try:
        reply = json.loads(raw, object_pairs_hook=unique)
        choices = reply["choices"]
        if reply["model"] != name or not isinstance(choices, list) or len(choices) != 1:
            raise RuntimeError("unexpected chat model or choices")
        choice = choices[0]
        message = choice["message"]
        if (choice["finish_reason"] != "stop" or message["role"] != "assistant"
                or message.get("tool_calls") or message.get("function_call")
                or not isinstance(message["content"], str)):
            raise RuntimeError("expected one complete text answer")
        return json.loads(message["content"], object_pairs_hook=unique)
    except (KeyError, TypeError, RecursionError) as exc:
        raise RuntimeError("invalid chat response") from exc
