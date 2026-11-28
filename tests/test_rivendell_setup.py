"""Offline installer safety checks; no Docker, network, real credentials or sudo."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('rivendell_setup', ROOT / 'deploy/setup-rivendell-db.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class RivendellSetupTests(unittest.TestCase):
    def test_private_credentials_and_loopback_configuration(self):
        calls = []

        def fake_docker(*args, data=None, timeout=60):
            calls.append((args, data))
            code, output, error = 0, '', ''
            if args[:2] in (('container', 'inspect'), ('volume', 'inspect')):
                code = 1
            elif args[:2] == ('image', 'inspect'):
                output = json.dumps([{'Id': 'sha256:fake', 'RepoDigests': []}])
            elif args[0] == 'inspect':
                output = json.dumps([{'HostConfig': {'PortBindings': {
                    '3306/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '3307'}]}}}])
            elif args[0] == 'exec':
                if data == 'SELECT VERSION();':
                    output = 'VERSION()\n8.4.13\n'
                elif any('--execute="$1"' in arg for arg in args):
                    sql = args[-1]
                    is_mcp = 'user=stillwater_mcp\n' in (data or '')
                    if ('private_security_fixture' in sql or sql.startswith(('UPDATE', 'DELETE', 'CREATE'))
                            or (is_mcp and sql.startswith('SELECT * FROM ') and 'briefing_' not in sql)):
                        code, error = 1, 'ERROR 1142: denied'
            return subprocess.CompletedProcess(args, code, output, error)

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for name in ('schema-draft.sql', 'mcp-views.sql', 'import-grants.sql'):
                (folder / name).write_text((ROOT / 'db' / name).read_text())
            state = folder / 'private'
            with patch.object(setup, 'STATE', state), patch.object(setup, 'PAYLOAD', folder), \
                 patch.object(setup.os, 'geteuid', return_value=0), \
                 patch.object(setup.socket, 'gethostname', return_value='rivendell'), \
                 patch.object(setup.socket, 'socket', return_value=MagicMock()), \
                 patch.object(setup, 'docker', side_effect=fake_docker), \
                 contextlib.redirect_stdout(io.StringIO()) as captured:
                setup.main()
            secrets = [(state / f'mysql-{role}-password').read_text() for role in ('root', 'mcp', 'import')]
            serialized_arguments = json.dumps([args for args, _ in calls])
            for value in secrets:
                self.assertNotIn(value, serialized_arguments)
                self.assertNotIn(value, captured.getvalue())
            for path in state.glob('*-password'):
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(state.stat().st_mode), 0o700)
            run_args = next(args for args, _ in calls if args[0] == 'run')
            self.assertEqual(run_args[run_args.index('--publish') + 1], '127.0.0.1:3307:3306')
            self.assertNotIn('--privileged', run_args)

    def test_existing_state_refused_without_docker_or_file_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory)
            original = state / 'preserve'
            original.write_text('unchanged')
            with patch.object(setup, 'STATE', state), patch.object(setup, 'PAYLOAD', ROOT / 'db'), \
                 patch.object(setup.os, 'geteuid', return_value=0), \
                 patch.object(setup.socket, 'gethostname', return_value='rivendell'), \
                 patch.object(setup, 'docker') as docker:
                with self.assertRaises(RuntimeError):
                    setup.main()
                docker.assert_not_called()
            self.assertEqual(original.read_text(), 'unchanged')
