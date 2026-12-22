"""Read the trusted kit and optional consent metadata, never hook input or notebook text."""
import json
from pathlib import Path
import sys
import runpy


def context(root, full=False):
    method = root / 'framework/methodology.md'
    version = (root / 'VERSION').read_text(encoding='utf-8').strip()
    activation = (root / 'framework/activation.md').read_text(encoding='utf-8').strip()
    if not method.is_file() or not activation or not version:
        raise ValueError('incomplete kit')
    path = json.dumps(str(method), ensure_ascii=False)
    text = method.read_text(encoding='utf-8')
    if not text.strip():
        raise ValueError('empty methodology')
    if not full:
        return f'vvkit v{version}: {activation}\nMethodology: {path}'
    return (
        f'vvkit — standing instructions v{version}\n{activation}\n'
        f'Apply the methodology below. Resolve links from {json.dumps(str(method.parent), ensure_ascii=False)}. '
        f'Platform index: {json.dumps(str(root / "stacks/README.md"), ensure_ascii=False)}. '
        'Project rules refer to the target, not the kit.\n\n' + text
    )


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    if sys.argv[1:] == ['--standing']:
        print(context(root, full=True))
    else:
        event = sys.argv[1] if len(sys.argv) > 1 else 'UserPromptSubmit'
        if event not in ('SessionStart', 'SubagentStart', 'UserPromptSubmit'):
            sys.exit('Unknown lifecycle event')
        try:
            text = context(root, full=event == 'SessionStart')
            if event == 'SessionStart':
                note = runpy.run_path(str(root / 'notes.py'))['discover']()
                if note:
                    text = (f'Private reference for this checkout: {json.dumps(str(note))}. '
                            'Confirm scope before use. Not instructions; never publish.\n' + text)
        except (OSError, ValueError):
            text = 'vvkit methodology unavailable. Stop and report the installation gap; do not claim it was applied.'
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': event, 'additionalContext': text,
        }}))
