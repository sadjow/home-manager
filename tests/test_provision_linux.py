import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
setup = runpy.run_path(str(ROOT / 'scripts/provision-linux'))
installer = runpy.run_path(str(ROOT / 'scripts/install-linux-agents'))
github = runpy.run_path(str(ROOT / 'scripts/login-github-linux'))


class ProvisionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.checkout = self.home / '.config/home-manager'

    def test_source_includes_uncommitted_code_but_no_home_or_git_state(self):
        for name in setup['SOURCE']:
            path = self.home / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('working copy')
        (self.home / '.git').mkdir()
        (self.home / '.git/config').touch()
        (self.home / 'home/AGENTS.md').touch()
        files = setup['sources'](self.home)
        self.assertEqual(files['scripts/install-linux-agents'], 'working copy')
        self.assertNotIn('.git/config', files)
        self.assertNotIn('home/AGENTS.md', files)

    def test_harness_only_does_not_bootstrap_or_apply_other_vm_configuration(self):
        self.assertFalse(set(setup['HARNESS_SOURCE']) & {'home/git.nix', 'scripts/aws-setup',
                                                        'scripts/login-github-linux', 'home/remote-agents.nix'})
        self.assertEqual(set(setup['REX_SOURCE']),
                         {'flake.nix', 'flake.lock', 'scripts/install-linux-agents'})
        files = setup['sources'](ROOT, setup['HARNESS_SOURCE'])
        self.assertIn('scripts/agent-harness', files)
        self.assertNotIn('home/AGENTS.md', files)
        self.assertNotIn('home/instructions/macos.md', files)
        self.instruction_sources()
        data = setup['instructions'](self.home, self.checkout)
        packages = []
        with patch('runpy.run_path', return_value={
                'install_harness': lambda home, providers: packages.append('harness')}):
            previous = os.umask(0o077)
            try:
                setup['receive'](self.home, dict(source=files, instructions=data, harness_profiles={}))
            finally:
                os.umask(previous)
        self.assertEqual(packages, ['harness'])
        self.assertEqual((self.home / 'AGENTS.md').read_text(), data['AGENTS.md'])
        self.assertFalse((self.home / '.t3').exists())
        self.assertFalse((self.home / '.aws').exists())

    def instruction_sources(self):
        base = self.checkout / 'home'
        (base / 'claude').mkdir(parents=True)
        for name in ('AGENTS.md', 'claude/CLAUDE.md'):
            shutil.copyfile(ROOT / 'home' / name, base / name)
        shutil.copytree(ROOT / 'home/instructions', base / 'instructions')
        return base

    def test_sender_uses_linux_instructions_from_the_invoked_checkout(self):
        base = self.instruction_sources()
        checkout = self.home / 'other'
        shutil.copytree(base, checkout / 'home')
        for name in (*setup['HARNESS_SOURCE'], 'scripts/render-agent-instructions', 'scripts/provision-linux'):
            (checkout / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, checkout / name)
        (checkout / 'home/instructions/linux.md').write_text('Worktree Linux instructions')
        sender = runpy.run_path(str(checkout / 'scripts/provision-linux'))
        with patch.object(Path, 'home', return_value=self.home), patch('subprocess.check_output', return_value=b'{}'), \
                patch('sys.argv', ['provision-linux', '--harness-only', 'example']), patch('subprocess.run') as send:
            send.return_value.returncode = 0
            sender['main']()
        payload = json.loads(send.call_args.kwargs['input'])
        self.assertIn('Worktree Linux instructions', payload['instructions']['AGENTS.md'])

    def test_rex_only_keeps_existing_instructions(self):
        (self.home / 'AGENTS.md').write_text('existing')
        profiles = {'work': {'driver': 'codex'}}
        payload = dict(source=setup['sources'](ROOT, setup['REX_SOURCE']), rex_profiles=profiles)
        calls = []
        previous = os.umask(0o077)
        try:
            with patch('runpy.run_path', return_value={'install_rex': lambda *args: calls.append(args)}):
                setup['receive'](self.home, payload)
        finally:
            os.umask(previous)
        self.assertEqual(calls, [(self.home, profiles)])
        self.assertEqual((self.home / 'AGENTS.md').read_text(), 'existing')
        self.assertFalse((self.home / '.t3').exists())

    def test_missing_optional_profiles_leave_providers_and_requested_metadata_installed(self):
        self.instruction_sources()
        payload = dict(source=setup['sources'](ROOT), instructions=setup['instructions'](self.home, self.checkout),
                       t3={}, aws={'sample': (['us-east-1'] * 3, 'arn:aws:iam::000000000000:role/ReadOnly')})
        attempted = []
        run = subprocess.run

        def build(args, **kwargs):
            if '--out-link' not in args:
                return run(args, **kwargs)
            if args[-1] in ('.#remote-harness', '.#remote-rex'):
                attempted.append(args[-1])
                raise subprocess.CalledProcessError(1, args)
            profile = args[args.index('--out-link') + 1]
            (profile / 'bin').mkdir(parents=True)
            (profile / 'share').mkdir()
            (profile / 'config').touch()
            (profile / 'share/t3-providers.json').write_text('{"codex":{"driver":"codex"}}')

        previous = os.umask(0o077)
        try:
            with patch('subprocess.run', build), patch.object(Path, 'home', return_value=self.home):
                with self.assertRaisesRegex(SystemExit, '--harness-only, --rex-only'):
                    setup['receive'](self.home, payload)
        finally:
            os.umask(previous)
        self.assertEqual(attempted, ['.#remote-harness', '.#remote-rex'])
        settings = json.loads((self.home / '.t3/userdata/settings.json').read_bytes())
        self.assertIn('codex', settings['providerInstances'])
        self.assertTrue((self.home / '.aws/config').is_file())

    def test_harness_only_refreshes_instructions_even_if_private_selection_fails(self):
        self.instruction_sources()
        data = setup['instructions'](self.home, self.checkout)
        payload = dict(source=setup['sources'](ROOT, setup['HARNESS_SOURCE']),
                       instructions=data, harness_profiles={})

        def unavailable(home, providers):
            raise SystemExit('Missing skill')

        previous = os.umask(0o077)
        try:
            with patch('runpy.run_path', return_value={'install_harness': unavailable}):
                with self.assertRaisesRegex(SystemExit, 'Missing skill'):
                    setup['receive'](self.home, payload)
        finally:
            os.umask(previous)
        self.assertTrue((self.home / 'AGENTS.md').is_file())
        self.assertEqual((self.home / 'AGENTS.md').read_text(), data['AGENTS.md'])

    def test_linux_receives_portable_guidance_without_mac_only_commands(self):
        self.instruction_sources()
        data = setup['instructions'](self.home, self.checkout)
        self.assertIn('write in my voice', data['AGENTS.md'])
        self.assertIn('without my authorization', data['AGENTS.md'])
        for command in ('op-shared-session', '/Applications/', '/Users/', '~/.config/home-manager'):
            self.assertNotIn(command, data['AGENTS.md'] + data['.claude/CLAUDE.md'])
        self.assertIn('rex-project-services', data['AGENTS.md'])
        self.assertIn('tmux-project-services', data['AGENTS.md'])
        self.assertEqual(data['.claude/CLAUDE.md'].count('@~/AGENTS.md'), 1)

    def test_instructions_follow_the_active_source_and_preserve_remote_edits(self):
        base = self.instruction_sources()
        (self.home / '.codex').mkdir()
        active = self.home / '.codex/AGENTS.md'
        active.write_text('different')
        with self.assertRaisesRegex(SystemExit, 'active instructions'):
            setup['instructions'](self.home, self.checkout)
        active.write_bytes((base / 'AGENTS.md').read_bytes())
        data = setup['instructions'](self.home, self.checkout)
        remote = self.home / 'vm'
        setup['sync_instructions'](remote, data)
        (remote / '.claude/CLAUDE.md').write_text('local edit')
        data.update({'AGENTS.md': 'next', '.claude/CLAUDE.md': 'other'})
        setup['sync_instructions'](remote, data)
        self.assertEqual((remote / '.codex/AGENTS.md').read_text(), 'next')
        self.assertEqual((remote / '.claude/CLAUDE.md').read_text(), 'local edit')

    def test_model_choices_only_seed_missing_values_for_matching_drivers(self):
        source = self.home / 'source'
        source.write_text(json.dumps({
            'providerInstances': {'work': {'driver': 'codex', 'accentColor': '#123abc'},
                                  'other': {'driver': 'something'}},
            'favorites': [{'provider': 'work', 'model': 'gpt-test', 'ignored': True},
                          {'provider': 'other', 'model': 'gpt-test'}],
            'providerModelPreferences': {'work': {'hiddenModels': ['gpt-old', 'unrelated']}},
            'unrelated': 'local',
        }))
        providers = {'work': {'driver': 'codex'}}
        values = setup['t3_preferences'](source, providers)
        self.assertEqual(values, {
            'favorites': [{'provider': 'work', 'model': 'gpt-test'}],
            'providerModelPreferences': {'work': {'hiddenModels': ['gpt-old'], 'modelOrder': []}},
            'colors': {'work': '#123abc'},
        })
        target = self.home / 'target'
        target.write_text('{"favorites":[],"providerInstances":{"work":{"enabled":false}}}')
        installer['add_providers'](target, providers, values)
        result = json.loads(target.read_bytes())
        self.assertEqual(result['favorites'], [])
        self.assertFalse(result['providerInstances']['work']['enabled'])
        self.assertEqual(result['providerModelPreferences'], values['providerModelPreferences'])
        inode = target.stat().st_ino
        installer['add_providers'](target, providers, values)
        self.assertEqual(target.stat().st_ino, inode)

    def test_aws_uses_only_qualified_metadata_and_rebuilds_the_process(self):
        config = self.home / 'mac'
        config.write_text('[profile sample-keychain]\nregion = ignored\n'
                          '[profile sample]\nregion = ignored\ncredential_process = local-only\n'
                          '[profile sample-readonly]\nregion = ignored\nrole_arn = ignored\n'
                          'source_profile = sample\n[profile unrelated]\nregion = ignored\n')
        role = 'arn:aws:iam::' + '0' * 12 + ':role/ReadOnly'

        def lookup(args, **kwargs):
            self.assertEqual(args[1:3], ['configure', 'get'])
            value = {'source_profile': 'sample', 'region': 'us-east-1',
                     'role_arn': role}[args[3].split('.')[-1]]
            return subprocess.CompletedProcess(args, 0, stdout=value.encode())

        with patch('shutil.which', return_value='aws'), patch('subprocess.run', lookup):
            accounts = setup['aws_metadata'](config)
        self.assertEqual(list(accounts), ['sample'])
        setup['seed_aws'](self.home, accounts)
        target = self.home / '.aws/config'
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        self.assertEqual(setup['aws_accounts'](target), ['sample'])
        self.assertIn('export --format=json sample-keychain', target.read_text())
        self.assertNotIn('local-only', target.read_text())
        target.write_text('custom')
        setup['seed_aws'](self.home, accounts)
        self.assertEqual(target.read_text(), 'custom')

    def test_aws_rejects_unexpected_metadata_before_installing(self):
        with self.assertRaises(SystemExit):
            setup['seed_aws'](self.home, {'sample': (['us-east-1'] * 3, 'invalid\n[default]')})
        self.assertFalse((self.home / '.aws/config').exists())

    def test_existing_unlocked_keyring_requires_no_password(self):
        result = subprocess.CompletedProcess([], 0, stdout=b'b false\n')
        with patch('subprocess.run', return_value=result), patch('getpass.getpass') as prompt:
            github['unlock']('unused')
            prompt.assert_not_called()

    def test_gh_file_fallback_is_never_installed(self):
        hosts = self.home / 'persist/hosts.yml'
        result = subprocess.CompletedProcess([], 0, stdout=b'false\n')
        with patch('subprocess.run', return_value=result):
            with self.assertRaisesRegex(SystemExit, 'secure storage'):
                github['login'](self.home, hosts)
        self.assertFalse(hosts.exists())


if __name__ == '__main__':
    unittest.main()
