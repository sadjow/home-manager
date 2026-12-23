import json
from pathlib import Path
import runpy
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

    def test_instructions_follow_the_active_source_and_preserve_remote_edits(self):
        base = self.home / '.config/home-manager/home'
        (base / 'claude').mkdir(parents=True)
        (base / 'AGENTS.md').write_text('updated')
        (base / 'claude/CLAUDE.md').write_text('@~/AGENTS.md')
        data = setup['instructions'](self.home)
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
