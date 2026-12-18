# Working on vv-agent-kit

Follow the repository instructions in [CLAUDE.md](CLAUDE.md). Complete its
[development loop](CLAUDE.md#development-loop) after every change, including the
commit, push, and local plugin refresh.

For modernization work, follow [the engineering plan](ENGINEERING.md).

For implementation work, use [the methodology](framework/methodology.md).
Edit shared engineering guidance under `framework/`, never its generated
copies. Run `python3 scripts/build-codex.py` to refresh both distributions and
`python3 scripts/build-codex.py --check` to check parity. See the
[adapter contract](docs/methodology-first.md).
