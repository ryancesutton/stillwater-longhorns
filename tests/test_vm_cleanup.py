"""Cleanup safety tests: temporary files and fake Docker metadata only."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('vm_cleanup', ROOT / 'deploy/reset-project-vms.py')
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


class CleanupSafetyTests(unittest.TestCase):
    def test_unlisted_path_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'preserve'
            path.write_text('keep')
            with self.assertRaises(RuntimeError):
                cleanup.remove_project_path('smaug', path)
            self.assertEqual(path.read_text(), 'keep')

    def test_link_target_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'preserve'
            target.mkdir()
            (target / 'file').write_text('keep')
            link = Path(folder) / 'deployment'
            link.symlink_to(target, target_is_directory=True)
            with patch.dict(cleanup.PATHS, {'smaug': (str(link),)}):
                cleanup.remove_project_path('smaug', link)
            self.assertFalse(link.is_symlink())
            self.assertEqual((target / 'file').read_text(), 'keep')

    def test_wrong_container_label_stops_before_deletion(self):
        calls = []
        def fake(args, **kwargs):
            calls.append(args)
            output = ''
            if args[1:3] == ['container', 'ls']:
                output = 'fake-container-id'
            elif args[1:3] == ['container', 'inspect']:
                output = json.dumps([{'Config': {'Labels': {'project': 'unrelated'}}}])
            return subprocess.CompletedProcess(args, 0, output, '')
        with patch.object(cleanup, 'run', side_effect=fake):
            with self.assertRaises(RuntimeError):
                cleanup.check_rivendell()
        self.assertFalse(any('rm' in args for args in calls))

    def test_default_preview_never_executes_system_commands(self):
        with patch('sys.argv', ['reset-project-vms.py']), \
             patch.object(cleanup.socket, 'gethostname', return_value='rivendell'), \
             patch.object(cleanup, 'run') as run, patch('builtins.print'):
            cleanup.main()
            run.assert_not_called()
