import json
import queue
import runpy
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


class Entry:
    def __init__(self, text='first'):
        self.text = text

    def get(self, *args):
        return self.text

    def delete(self, *args):
        self.text = ''

    def insert(self, index, text):
        self.text = text + self.text

    def focus_set(self):
        pass


class ComposerTests(unittest.TestCase):
    def test_slow_send_and_failure_preserve_drafts(self):
        module = runpy.run_path('companion.pyw', run_name='test')
        cls = module['Companion']
        globals_ = cls.submit.__globals__
        with tempfile.TemporaryDirectory() as folder:
            globals_['BASE'] = Path(folder)
            globals_['CONFIG'] = {'rollout': str(Path(folder) / 'missing')}
            app = cls.__new__(cls)
            app.sending = app.closed = False
            app.entry = Entry()
            app.attachments, app.pending = [], []
            app.events = queue.Queue()
            app.status = SimpleNamespace(set=lambda text: None)
            app.root = SimpleNamespace(after=lambda *args: None)
            app.attach_paths_in_text = lambda text: (text, False)
            app.jump_latest = app.refresh_attachments = lambda: None
            app.append = lambda *args: {}
            with patch.object(threading.Thread, 'start'):
                app.submit()
                self.assertEqual(app.entry.text, '')
                first = app.pending[-1]
                app.entry.text = 'first'
                app.events.put(('sent', 'first', first))
                app.poll()
                self.assertEqual(app.entry.text, 'first')
                app.submit()
                second = app.pending[-1]
                app.events.put(('error', 'offline', second))
                app.poll()
                self.assertEqual(app.entry.text, 'first')
                recovered = json.loads((Path(folder) / 'failed-drafts.jsonl').read_text())
                self.assertEqual(recovered['text'], 'first')


class StartupTests(unittest.TestCase):
    def test_wake_does_not_send_message(self):
        from codex_startup import wake_desktop, wake_url
        opened = []
        thread = '00000000-0000-4000-8000-000000000001'
        wake_desktop({'thread': thread}, opener=opened.append)
        self.assertEqual(opened, ['codex://threads/wake/' + thread])
        with self.assertRaises(ValueError):
            wake_url('invalid?prompt=hello')
