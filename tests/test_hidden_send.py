import runpy
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch


class HiddenSendTests(unittest.TestCase):
    def test_queue_process_requests_hidden_startup(self):
        module = runpy.run_path('companion.pyw', run_name='test')
        send = module['queue_message']
        send.__globals__['CONFIG'] = {'codex': 'codex.exe', 'thread': 'synthetic-chat'}
        with patch.object(subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout='queued', stderr='')) as run:
            self.assertEqual(send('test message'), 'queued')
        args, kwargs = run.call_args
        self.assertNotIn('--resume', args[0])
        self.assertTrue(kwargs['creationflags'] & subprocess.CREATE_NO_WINDOW)
        self.assertTrue(kwargs['startupinfo'].dwFlags & subprocess.STARTF_USESHOWWINDOW)
        self.assertEqual(kwargs['startupinfo'].wShowWindow, subprocess.SW_HIDE)


if __name__ == '__main__':
    unittest.main()
