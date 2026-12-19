"""Deliver the packaged entry only. Never read project files or log prompts."""
import json
from pathlib import Path
import sys


def standing(root):
    method = root / 'framework' / 'methodology.md'
    version = (root / 'VERSION').read_text(encoding='utf-8').strip()
    return (
        f'vvkit — standing instructions v{version} for every engineering task. '
        'Apply the methodology below and read the applicable linked procedure before acting. '
        'Project instructions refer to the target project, not the kit. '
        f'Resolve these links from {json.dumps(str(method.parent), ensure_ascii=False)}. '
        f'For platform-specific work use {json.dumps(str(root / "stacks" / "README.md"), ensure_ascii=False)}.\n\n'
        + method.read_text(encoding='utf-8')
    )


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    if sys.argv[1:] == ['--standing']:
        print(standing(root))
    else:
        try:
            text = standing(root)
        except (OSError, UnicodeError):
            text = 'vvkit methodology unavailable. Report the installation gap; do not claim it was applied.'
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': 'UserPromptSubmit', 'additionalContext': text,
        }}))
