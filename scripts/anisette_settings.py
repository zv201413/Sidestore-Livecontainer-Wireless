"""Choose the user's saved Anisette server, including an existing iLoader setting."""
import json
import os
from pathlib import Path
import sys

DEFAULT_SERVER = 'ani.iloader.app'


def server_value(value):
    if not isinstance(value, str):
        return None
    value = value.strip().rstrip('/')
    if not value or any(character.isspace() for character in value):
        return None
    if '://' in value and not value.startswith(('http://', 'https://')):
        return None
    return value


def default_anisette_server(settings, iloader_preferences=None):
    saved = server_value(settings.get('anisette_server'))
    if saved:
        return saved
    if iloader_preferences is not None:
        paths = [Path(iloader_preferences)]
    elif sys.platform == 'win32':
        paths = [Path(os.environ.get('APPDATA', Path.home() / 'AppData/Roaming')) /
                 'me.nabdev.iloader/preferences.json']
    elif sys.platform == 'darwin':
        paths = [Path.home() / 'Library/Application Support/me.nabdev.iloader/preferences.json']
    else:
        paths = [Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share')) /
                 'me.nabdev.iloader/preferences.json']
    for path in paths:
        try:
            preferences = json.loads(path.read_text(encoding='utf-8'))
            if isinstance(preferences, dict):
                server = server_value(preferences.get('anisetteServer3-1'))
                if server:
                    return server
        except (OSError, ValueError):
            pass
    return DEFAULT_SERVER
