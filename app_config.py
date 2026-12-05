"""Private local configuration. No machine-specific settings ship in the repo."""
import json
import os
from pathlib import Path
from uuid import UUID


def data_dir():
    override = os.environ.get('MAIN_DOT_HOME')
    return Path(override).expanduser() if override else Path(os.environ.get('LOCALAPPDATA', str(Path.home() / 'AppData' / 'Local'))) / 'MainDot'


def load_config():
    path = data_dir() / 'config.json'
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def validate_config(config):
    if not isinstance(config, dict):
        raise ValueError('Configuration must be a JSON object.')
    for key in ('codex', 'thread', 'rollout'):
        if not isinstance(config.get(key), str) or not config[key].strip():
            raise ValueError(f'Missing {key} in local configuration.')
    try:
        UUID(config['thread'])
    except ValueError as exc:
        raise ValueError('Chat ID must be a UUID.') from exc
    if not Path(config['rollout']).is_file():
        raise ValueError('The configured conversation log does not exist.')
