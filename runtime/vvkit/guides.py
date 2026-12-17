"""Read selected workflow instructions from trusted kit sources or a built archive."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile


# Include only workflows reviewed for host-independent use. Names and paths are
# fixed here so a CLI argument can never turn into an arbitrary file read.
GUIDES = {
    "orchestrating-work": ("roles.json",),
    "debugging-systematically": (),
    "writing-logs": (),
    "applying-architecture-principles": (),
    "designing-changes": (),
    "planning-changes": ("executing-a-plan.md",),
    "delegating-work": ("worker-routing.md", "subagent-reference.md"),
    "choosing-subagent-models": ("host.md",),
    "reviewing-code": ("local-review.md",),
    "reflecting-on-changes": ("self-review.md",),
    "verifying-changes": (),
}

# Roles outside the portable set stay inline when the host lacks a matching skill.
INLINE = {
    "architecture-surveyor": "an architecture survey of related code and ownership",
    "writing-tests": "the project's testing guidance",
    "writing-comments": "the project's comment conventions",
    "committing-changes": "the project's commit rules",
}


def portable(text):
    def reference(match):
        name = match[1]
        if name in GUIDES:
            return f"`guide {name}`"
        if name in INLINE:
            return INLINE[name]
        raise ValueError(f"unmapped workflow reference {name}")

    return re.sub(r"`vvkit:([a-z-]+)`", reference, text)


def collect(root):
    catalog = {}
    for name, references in GUIDES.items():
        folder = root / "skills" / name
        front, body = (folder / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1:]
        fields = dict(line.split(": ", 1) for line in front.strip().splitlines())
        if fields["name"] != name or not fields["description"].startswith("Use when"):
            raise ValueError(f"invalid guide metadata for {name}")
        docs = {}
        for file in references:
            if "references/" + file not in body:
                raise ValueError(f"missing link to {file} in {name}")
            path = folder / "references" / file
            if file in ("host.md", "subagent-reference.md"):
                path = root / "runtime/host-notes.md"
            docs[file] = portable(path.read_text(encoding="utf-8"))
        catalog[name] = dict(description=fields["description"], body=portable(body.strip()),
                             references=docs)
    return catalog


def read(name=None, reference=None):
    if reference is not None and not name:
        raise ValueError("specify the guide name before --reference")
    archive = getattr(__loader__, "archive", None)
    if archive:
        with ZipFile(archive) as package:
            catalog = json.loads(package.read("guides.json"))
    else:
        catalog = collect(Path(__file__).resolve().parents[2])
    if name is None:
        return dict(schema=1, guides={key: entry["description"] for key, entry in catalog.items()})
    if name not in catalog:
        raise ValueError("unknown portable guide")
    entry = catalog[name]
    if reference is not None and reference not in entry["references"]:
        raise ValueError("unknown guide reference")
    body = entry["references"][reference] if reference else entry["body"]
    return dict(schema=1, name=name, reference=reference, references=sorted(entry["references"]),
                usage="Use the current vvkit launcher for all subcommands, including checkout examples. "
                      "Read references with guide NAME --reference FILE. Host permissions still apply.",
                sha256=hashlib.sha256(body.encode()).hexdigest(), body=body)


def roles():
    """Read trusted role definitions independently of host routing profiles."""
    return json.loads(read("orchestrating-work", "roles.json")["body"])
