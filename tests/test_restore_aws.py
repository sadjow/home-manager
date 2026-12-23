from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


root = Path(__file__).resolve().parents[1]
program = runpy.run_path(str(root / 'scripts/restore-aws'))
functions = program['main'].__globals__


class RestoreAwsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        home = patch.object(Path, 'home', return_value=self.home)
        home.start()
        self.addCleanup(home.stop)
        self.map = self.home / '.config/remote-agents/aws-1password.json'
        self.map.parent.mkdir(parents=True)
        self.config = dict(host='test-vm', account='my.1password.com', host_key='ssh-ed25519 test',
                           vault='a' * 26, profiles={'test-dev':
                           dict(item='b' * 26, key_field='id', secret_field='secret')})
        self.map.write_text(json.dumps(self.config))
        self.map.chmod(0o600)
        self.output = io.StringIO()
        capture = redirect_stdout(self.output)
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def test_private_map_is_bound_to_one_host_and_requires_distinct_fields(self):
        read = program['read_map']
        self.assertEqual(read(self.map, 'test-vm'), self.config)
        with self.assertRaises(SystemExit):
            read(self.map, 'other-host')
        self.map.chmod(0o644)
        with self.assertRaises(SystemExit):
            read(self.map, 'test-vm')
        self.map.chmod(0o600)
        self.config['profiles']['test-dev']['key_field'] = 'secret'
        self.map.write_text(json.dumps(self.config))
        with self.assertRaises(SystemExit):
            read(self.map, 'test-vm')

    def test_ssh_pins_the_destination_even_if_the_alias_changes(self):
        args = program['ssh_command'](self.config, self.home)
        self.assertIn('StrictHostKeyChecking=yes', args)
        self.assertIn('HostKeyAlias=test-vm', args)
        self.assertIn('GlobalKnownHostsFile=/dev/null', args)
        self.assertIn('ForwardAgent=no', args)
        self.assertIn('-T', args)
        self.assertEqual((self.home / 'known_hosts').read_text(), 'test-vm ssh-ed25519 test\n')

    def test_missing_profiles_and_locked_vault_fail_closed(self):
        for code, data in [(1, b'{}'), (0, b'{}'), (0, b'{"test-dev":0}')]:
            with patch('subprocess.run', return_value=subprocess.CompletedProcess([], code, data)), \
                    self.assertRaises(SystemExit):
                program['missing'](['unused'], ['test-dev'])

    def test_no_work_status_and_cancellation_never_start_1password(self):
        for status, saved in [(False, True), (True, False), (False, False)]:
            data = json.dumps({'test-dev': saved}).encode()
            with patch.dict(program['setup'], aws_accounts=lambda _: ['test-dev']), \
                    patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, data)) as run, \
                    patch('subprocess.Popen', side_effect=AssertionError('unexpected process')), \
                    patch('sys.stdin.isatty', return_value=True), patch('sys.stdout.isatty', return_value=True), \
                    patch('builtins.input', return_value='') as prompt:
                self.assertEqual(program['main']('test-vm', status), 0)
                self.assertEqual(prompt.call_count, int(not saved and not status))
                run.assert_called_once()
                self.assertTrue(run.call_args.args[0][-1].endswith('--inventory'))

    def test_remote_already_has_entry_or_declines_before_authorization(self):
        for line, expected in [('PRESENT', True), ('', False), ('unexpected', False)]:
            local = [sys.executable, '-I', '-c', f'print({line!r})']
            with patch('subprocess.run', side_effect=AssertionError('unexpected authorization')):
                self.assertEqual(program['restore'](local, self.config, 'test-dev'), expected)

    def test_map_check_requests_only_metadata_and_never_prints_unexpected_data(self):
        for answer in (b'string\nconcealed\n', b'string\nunrecognized\n'):
            with patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, answer)) as run:
                if b'concealed' in answer:
                    self.assertEqual(program['check_map'](self.config, ['test-dev']), 0)
                else:
                    with self.assertRaises(SystemExit):
                        program['check_map'](self.config, ['test-dev'])
                args = run.call_args.args[0]
                self.assertEqual(args[1:], ['inject', '--account', 'my.1password.com'])
                expressions = run.call_args.kwargs['input'].splitlines()
                self.assertEqual(len(expressions), 2)
                self.assertTrue(all(x.endswith(b'?attribute=type }}') for x in expressions))
        self.assertNotIn('unrecognized', self.output.getvalue())

    def test_simulated_1password_pipe_to_linux_receiver_requires_success_from_both(self):
        # Only temporary executables and an in-memory vault participate in this test.
        cli = self.home / '.nix-profile/bin/op-shared-session'
        cli.parent.mkdir(parents=True)
        server = r"""
import runpy, sys
from types import SimpleNamespace
from unittest.mock import patch
setup = runpy.run_path(sys.argv[1])
name = 'test-dev'
assert sys.argv[2] == '~/.local/bin/aws-setup --restore ' + name
saved = set()
def store(args, env, **kwargs):
    assert args == ['aws-vault', 'add', '--no-add-config', '--env', name + '-keychain']
    assert env['AWS_ACCESS_KEY_ID'] == 'A' * 20 and env['AWS_SECRET_ACCESS_KEY'] == 'x' * 40
    saved.add(name)
    return SimpleNamespace(returncode=0)
restore = setup['restore']
with patch.dict(restore.__globals__, stored=lambda *_: saved, verify=lambda *_: True), \
        patch('subprocess.run', store):
    result = restore({}, name, sys.stdin.buffer)
assert bool(saved) == (result == 0)
sys.exit(result)
"""
        local = [sys.executable, '-I', '-c', server, str(root / 'scripts/aws-setup')]
        for exit_code in (0, 1):
            cli.write_text('#!/bin/sh\n'
                           '[ "$*" = "inject --account my.1password.com" ] || exit 2\n'
                           'read -r first && read -r second || exit 3\n'
                           'case "$first$second" in */id*/*secret*) ;; *) exit 4 ;; esac\n'
                           f'printf "%s\\n%s\\n" "{"A" * 20}" "{"x" * 40}"\nexit {exit_code}\n')
            cli.chmod(0o700)
            self.assertEqual(program['restore'](local, self.config, 'test-dev'), exit_code == 0)
        self.assertNotIn('xxxx', self.output.getvalue())


if __name__ == '__main__':
    unittest.main()
