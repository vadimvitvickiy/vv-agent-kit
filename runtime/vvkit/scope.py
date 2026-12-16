"""Local path inventory. Ownership is a separate decision by the coordinator."""
import os
from functools import partial

from . import local


def inventory(repo, base):
    git = partial(local.git, repo)
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("--repo must point to the worktree root")

    def paths(*args):
        return [os.fsdecode(path) for path in git(*args).split(b"\0") if path]

    start = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").decode().strip()
    head = git("rev-parse", "--verify", "HEAD").decode().strip()
    diff = ("diff", "--no-renames", "--name-only", "-z")
    return {
        "base": start, "head": head,
        "committed": paths(*diff, start, head, "--"),
        "staged": paths(*diff, "--cached", head, "--"),
        "unstaged": paths(*diff, "--"),
        "untracked": paths("ls-files", "-z", "--others", "--exclude-standard"),
    }
