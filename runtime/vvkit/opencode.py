"""ACP client for a single text-only review in an empty workspace."""
import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path

from .process import LIMIT, abort
from .profiles import RateLimited, unique

MODE = "vvkit-review"


async def exchange(reader, writer, cwd, model, prompt):
    session = None
    chunks = []
    remaining = LIMIT

    async def call(number, method, **params):
        nonlocal remaining
        request = dict(jsonrpc="2.0", id=number, method=method, params=params)
        writer.write((json.dumps(request) + "\n").encode())
        while True:
            line = await reader.readline()
            remaining -= len(line)
            if remaining < 0:
                raise RuntimeError("ACP exceeded stdout limit")
            if not line:
                raise RuntimeError("ACP closed before completing the request")
            message = json.loads(line.decode(), object_pairs_hook=unique)
            if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
                raise RuntimeError("invalid ACP response")
            if message.get("method") == "session/update":
                event = message["params"]
                if not session or event["sessionId"] != session:
                    raise RuntimeError("unexpected ACP session")
                update = event["update"]
                kind = update["sessionUpdate"]
                if kind in ("tool_call", "tool_call_update"):
                    raise RuntimeError("tools are forbidden in this review")
                if method == "session/prompt":
                    if kind in ("config_option_update", "current_mode_update"):
                        raise RuntimeError("worker configuration changed during review")
                    if kind == "agent_message_chunk":
                        content = update["content"]
                        if content["type"] != "text" or len(chunks) >= 1024:
                            raise RuntimeError("unexpected worker content")
                        chunks.append(content["text"])
                continue
            if message.get("id") == number and "error" in message:
                data = message["error"].get("data")
                if isinstance(data, dict) and data.get("status") == 429:
                    raise RateLimited(data.get("retryAfterMs"))
            if "method" in message or message.get("id") != number or "error" in message:
                raise RuntimeError(f"unexpected ACP request or failure during {method}")
            return message["result"]

    if (await call(1, "initialize", protocolVersion=1, clientCapabilities={}))["protocolVersion"] != 1:
        raise RuntimeError("unsupported ACP version")
    session = (await call(2, "session/new", cwd=cwd, mcpServers=[]))["sessionId"]
    if not isinstance(session, str) or not session:
        raise RuntimeError("missing ACP session")
    for number, (key, value) in enumerate((("mode", MODE), ("model", model)), 3):
        result = await call(number, "session/set_config_option", sessionId=session,
                            configId=key, value=value)
        options = {item["id"]: item.get("currentValue") for item in result["configOptions"]}
        if options.get(key) != value or options.get("mode") != MODE:
            raise RuntimeError(f"ACP did not confirm {key}")
    if prompt is None:
        return {"mode": options["mode"], "model": options["model"]}
    reply = await call(5, "session/prompt", sessionId=session,
                       prompt=[{"type": "text", "text": prompt}])
    if reply["stopReason"] != "end_turn":
        raise RuntimeError("ACP review did not complete")
    return json.loads("".join(chunks), object_pairs_hook=unique)


async def isolated(prompt, model, timeout):
    executable = shutil.which("opencode")
    if not executable:
        raise RuntimeError("OpenCode is not installed")
    with tempfile.TemporaryDirectory() as home:
        root = Path(home)
        workspace = root / "workspace"
        workspace.mkdir()
        agents = root / ".config/opencode/agents"
        agents.mkdir(parents=True)
        (agents / (MODE + ".md")).write_text("""---
description: Review only the supplied text
mode: primary
permissions:
  - action: "*"
    resource: "*"
    effect: deny
---
Return the requested JSON only. Do not call tools.
""")
        process = await asyncio.create_subprocess_exec(
            executable, "acp", cwd=workspace, env={"HOME": home, "PATH": os.defpath},
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, start_new_session=os.name == "posix")
        try:
            return await asyncio.wait_for(exchange(process.stdout, process.stdin,
                                                   str(workspace), model, prompt), timeout)
        except asyncio.TimeoutError as exc:
            raise TimeoutError("OpenCode deadline exceeded") from exc
        except (KeyError, TypeError, AttributeError) as exc:
            raise RuntimeError("invalid ACP message") from exc
        finally:
            process.stdin.close()
            try:
                await asyncio.wait_for(process.wait(), 3)
            except asyncio.TimeoutError:
                await abort(process)


def run_worker(prompt, model, timeout=90):
    return asyncio.run(isolated(prompt, model, timeout))
