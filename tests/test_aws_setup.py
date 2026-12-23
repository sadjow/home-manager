from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


program = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/aws-setup'))
choose = program['choose']
configure = program['configure']
verify = program['verify']
functions = configure.__globals__


class AwsSetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.names = ['dev-one', 'two-dev', 'three-production']
        self.screen = io.StringIO()
        output = redirect_stdout(self.screen)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)
        # This suite never allows a real AWS or keyring process.
        guard = patch('subprocess.run', side_effect=AssertionError('unexpected subprocess'))
        guard.start()
        self.addCleanup(guard.stop)

    def test_selects_only_named_or_numbered_accounts(self):
        self.assertEqual(choose(self.names, 'two-dev, 1, 2'), ['two-dev', 'dev-one'])
        self.assertEqual(choose(self.names, '3'), ['three-production'])
        self.assertEqual(choose(self.names, ''), [])
        self.assertEqual(choose(self.names, '0'), [])
        for answer in ('4', 'dev-one,unknown', '-1', '1,0'):
            with self.assertRaises(ValueError):
                choose(self.names, answer)

    def test_status_and_cancel_never_prompt_the_keyring_or_contact_aws(self):
        with patch.dict(functions, aws_accounts=lambda _: self.names, query=lambda *_: None), \
                patch('os.chdir'), patch('sys.stdin.isatty', return_value=True), \
                patch('sys.stdout.isatty', return_value=True), patch('builtins.input', return_value='') as read:
            self.assertEqual(program['main'](True), 0)
            read.assert_not_called()
            self.assertEqual(program['main'](False), 0)
        self.assertIn('Cancelado', self.screen.getvalue())

    def test_missing_then_stored_only_adds_once(self):
        keys, added, verified = set(), [], []

        def add(env, name):
            keys.add(name)
            added.append(name)
            return True

        with patch.dict(functions, stored=lambda *_: keys, add=add,
                        verify=lambda _, name: verified.append(name) is None):
            for _ in range(2):
                self.assertEqual(configure({}, ['two-dev']), 0)
        self.assertEqual(added, ['two-dev'])
        self.assertEqual(verified, ['two-dev', 'two-dev'])

    def test_vault_failure_or_unconfirmed_add_blocks_verification(self):
        with patch.dict(functions, stored=lambda *_: None):
            self.assertEqual(configure({}, ['two-dev']), 1)
        for result in (False, True):
            with patch.dict(functions, stored=lambda *_: set(), add=lambda *_: result):
                self.assertEqual(configure({}, ['two-dev']), 1)

    def test_one_failure_does_not_overwrite_keys_or_skip_another_selected_account(self):
        checked = []

        def check(env, name):
            checked.append(name)
            return name == 'two-dev'

        with patch.dict(functions, stored=lambda *_: set(self.names), verify=check):
            self.assertEqual(configure({}, self.names[:2]), 1)
        self.assertEqual(checked, self.names[:2])
        self.assertIn('Não foi possível confirmar', self.screen.getvalue())
        self.assertIn('two-dev-readonly', self.screen.getvalue())

    def test_checks_only_the_expected_assumed_role_and_never_falls_back(self):
        account = '0' * 12
        role = f'arn:aws:iam::{account}:role/path/example'
        caller = f'arn:aws:sts::{account}:assumed-role/example/session'
        env = program['environment'](self.home)
        for returned in (caller, caller.replace('example', 'other'), caller.replace(account, '1' * 12), None):
            calls = []

            def query(child, *args):
                if args[1] == 'configure':
                    return 'two-dev' if args[-1].endswith('source_profile') else role
                self.assertNotEqual(child['HOME'], env['HOME'])
                calls.append(args[:5])
                return returned

            with patch.dict(functions, query=query):
                self.assertEqual(verify(env, 'two-dev'), returned == caller)
            self.assertEqual(calls, [('aws', '--profile', 'two-dev-readonly', 'sts', 'get-caller-identity')])
        self.assertNotIn(account, self.screen.getvalue())

    def test_ignores_other_credentials_and_stops_on_wrong_source(self):
        with patch.dict(os.environ, {'AWS_PROFILE': 'unrelated', 'AWS_ENDPOINT_URL': 'unused'}):
            env = program['environment'](self.home)
        self.assertNotIn('AWS_PROFILE', env)
        self.assertNotIn('AWS_ENDPOINT_URL', env)
        self.assertEqual(env['AWS_SHARED_CREDENTIALS_FILE'], os.devnull)
        self.assertEqual(env['AWS_EC2_METADATA_DISABLED'], 'true')
        with patch.dict(functions, query=lambda *_: 'different'):
            self.assertFalse(verify(env, 'two-dev'))

    def test_restore_never_requests_input_for_existing_or_locked_entries(self):
        for saved in (None, {'two-dev'}):
            with patch.dict(functions, stored=lambda *_: saved):
                result = program['restore']({}, 'two-dev', None)
                self.assertEqual(result, 1 if saved is None else 0)
        self.assertNotIn('READY', self.screen.getvalue())

    def test_restore_does_not_write_on_cancellation_wrong_identity_or_concurrent_add(self):
        data = b'A' * 20 + b'\n' + b'x' * 40 + b'\n'
        for payload, identity, latest in [(data, True, set()), (data + b'OK\n', False, set()),
                                           (data + b'OK\n', True, {'two-dev'}),
                                           (data + b'OK\n', True, None),
                                           (data + b'extra\nOK\n', True, set())]:
            states = iter([set(), latest])
            with patch.dict(functions, stored=lambda *_: next(states), verify=lambda *_: identity):
                program['restore']({}, 'two-dev', io.BytesIO(payload))
        self.assertNotIn('xxxx', self.screen.getvalue())

    def test_restore_checks_role_before_and_after_writing_to_aws_vault(self):
        checks = []
        states = iter([set(), set(), {'two-dev'}])
        def check(env, name, credentials=None):
            checks.append((name, credentials is not None))
            return True

        with patch.dict(functions, stored=lambda *_: next(states), verify=check), \
                patch('subprocess.run') as run:
            run.return_value.returncode = 0
            data = b'A' * 20 + b'\n' + b'x' * 40 + b'\nOK\n'
            self.assertEqual(program['restore']({}, 'two-dev', io.BytesIO(data)), 0)
        self.assertEqual(checks, [('two-dev', True), ('two-dev', False)])
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], ['aws-vault', 'add', '--no-add-config', '--env', 'two-dev-keychain'])
        self.assertEqual(run.call_args.kwargs['env']['AWS_SECRET_ACCESS_KEY'], 'x' * 40)
        self.assertNotIn('xxxx', self.screen.getvalue())


if __name__ == '__main__':
    unittest.main()
