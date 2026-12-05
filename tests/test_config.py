import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from app_config import data_dir, load_config, validate_config


class ConfigTests(unittest.TestCase):
    def test_private_folder_and_missing_config(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {'MAIN_DOT_HOME': folder}):
            self.assertEqual(data_dir(), Path(folder))
            self.assertEqual(load_config(), {})
            self.assertFalse((Path(folder) / 'config.json').exists())

    def test_validates_local_log_and_chat_id(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / 'synthetic.jsonl'
            log.write_text('')
            config = {'codex': 'codex.exe', 'thread': '00000000-0000-4000-8000-000000000001', 'rollout': str(log)}
            validate_config(config)
            with self.assertRaises(ValueError):
                validate_config({**config, 'thread': 'not-an-id'})
            with self.assertRaises(ValueError):
                validate_config({**config, 'rollout': str(log) + '.missing'})

    def test_invalid_json_does_not_crash_import(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {'MAIN_DOT_HOME': folder}):
            (Path(folder) / 'config.json').write_text('{')
            self.assertEqual(load_config(), {})


if __name__ == '__main__':
    unittest.main()
