"""Bound the lifetime and stdout of a one-shot text worker."""
import asyncio
import os
import signal

LIMIT = 1024 * 1024


def child_environment():
    """Keep HTTP worker credentials and repository overrides out of child processes."""
    return {key: value for key, value in os.environ.items()
            if key not in ("VVKIT_CHAT_API_KEY", "DEEPSEEK_API_KEY") and not key.startswith("GIT_")}


async def _exchange(child, prompt):
    child.stdin.write(prompt.encode())
    child.stdin.close()
    try:
        await child.stdout.readexactly(LIMIT + 1)
    except asyncio.IncompleteReadError as end:
        output = end.partial
    else:
        raise RuntimeError("worker exceeded stdout limit")
    code = await child.wait()
    if code:
        raise RuntimeError(f"worker exited with status {code}")
    return output.decode()


async def _reap(child):
    # Drain a paused pipe so the process waiter can finish.
    while await child.stdout.read(65536):
        pass
    await child.wait()


async def abort(child):
    try:
        # A descendant may hold stdout open after its parent exits.
        if os.name == "posix":
            os.killpg(child.pid, signal.SIGKILL)
        elif child.returncode is None:
            child.kill()
    except ProcessLookupError:
        pass
    try:
        await asyncio.wait_for(_reap(child), 1)
    except asyncio.TimeoutError:
        pass  # A detached process can outlive the group.


async def _run(command, cwd, prompt, env, timeout):
    child = await asyncio.create_subprocess_exec(
        *command, cwd=cwd, env=env, stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        start_new_session=os.name == "posix")
    try:
        return await asyncio.wait_for(_exchange(child, prompt), timeout)
    except BaseException as exc:
        await abort(child)
        if isinstance(exc, asyncio.TimeoutError):
            raise TimeoutError("worker deadline exceeded") from exc
        raise


def run(command, *, cwd, prompt, timeout, env=None):
    if env is None:
        env = child_environment()
    return asyncio.run(_run(command, cwd, prompt, env, timeout))
