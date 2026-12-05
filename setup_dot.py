"""Interactive setup for one existing local Codex chat."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from uuid import UUID
from app_config import data_dir, validate_config


def main():
    if os.name != 'nt':
        raise SystemExit('Main Dot currently supports Windows only.')
    home = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex')))
    print('Main Dot connects to an existing Codex chat. Keep Codex running.')
    print('Choose an executable that supports: queue --thread ID --message TEXT')
    default = shutil.which('codex.exe') or ''
    executable = input(f'Codex executable [{default}]: ').strip().strip('"') or default
    if not executable:
        raise ValueError('A compatible Codex executable is required.')
    result = subprocess.run([executable, 'queue', '--help'], capture_output=True,
                            text=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
    help_text = result.stdout + result.stderr
    if result.returncode or '--thread' not in help_text or '--message' not in help_text:
        raise ValueError('This executable does not advertise the required queue command. Use a compatible desktop-bundled executable.')
    chat_id = input('Existing chat ID (UUID): ').strip()
    UUID(chat_id)
    matches = list((home / 'sessions').rglob(f'*{chat_id}*.jsonl'))
    suggestion = str(matches[0]) if len(matches) == 1 else ''
    rollout = input(f'Conversation JSONL path [{suggestion}]: ').strip().strip('"') or suggestion
    config = {'codex': executable, 'thread': chat_id, 'rollout': rollout,
              'pet_state_db': str(home / '.codex-global-state.sqlite'),
              'toolbar_width': 120, 'toolbar_mode': 'manual'}
    validate_config(config)
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'config.json'
    if path.exists():
        if input('Replace the existing local Main Dot configuration? [y/N]: ').strip().lower() != 'y':
            print('Configuration kept.')
            return
    path.write_text(json.dumps(config, indent=2), encoding='utf-8')
    print(f'Saved local configuration to {path}. Run Open Main Dot.cmd.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f'Setup failed: {exc}')
