"""Single-turn chat completions. Bind the model namespace to the trusted origin."""
import json
from http.client import HTTPConnection, HTTPException, HTTPSConnection

from .host import LIMIT, chat_settings
from .profiles import RateLimited, unique


def run_worker(prompt, model, timeout=90):
    secure, host, name, key = chat_settings(model)
    connection = HTTPSConnection if secure else HTTPConnection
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
