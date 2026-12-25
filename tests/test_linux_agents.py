import json
from io import StringIO
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


installer = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/install-linux-agents'))
install_commands = installer['install_commands']
configure_opencode = installer['configure_opencode']
add_providers = installer['add_providers']
prepare_profiles = installer['prepare_profiles']


class LinuxAgentsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)

    def test_preserves_an_existing_cli_and_restores_a_missing_link(self):
        profile = self.home / 'profile'
        (profile / 'bin').mkdir(parents=True)
        for name in ('codex', 'claude'):
            (profile / 'bin' / name).touch()
        commands = self.home / '.local/bin'
        commands.mkdir(parents=True)
        (commands / 'codex').symlink_to('installed-by-t3')
        install_commands(self.home, profile)
        (commands / 'claude').unlink()
        install_commands(self.home, profile)
        self.assertEqual((commands / 'codex').readlink(), Path('installed-by-t3'))
        self.assertTrue((commands / 'claude').samefile(profile / 'bin/claude'))

    def test_only_portable_skills_reach_linux_profiles_and_existing_paths_survive(self):
        profile = self.home / 'profile'
        source = profile / 'share/skills/example'
        source.mkdir(parents=True)
        (source / 'SKILL.md').touch()
        providers = {'work': {'driver': 'claudeAgent', 'config': {'homePath': '~/.claude-work'}}}
        own = self.home / '.claude/skills/example'
        own.mkdir(parents=True)
        (own / 'SKILL.md').write_text('local')
        for _ in range(2):
            installer['install_skills'](self.home, profile, providers)
        for directory in ('.agents', '.claude-work'):
            self.assertTrue((self.home / directory / 'skills/example').samefile(source))
            self.assertEqual((self.home / directory).stat().st_mode & 0o777, 0o700)
        self.assertEqual((own / 'SKILL.md').read_text(), 'local')
        self.assertFalse((self.home / '.config/skills-private').exists())

    def test_skill_destinations_are_checked_before_writing_any_links(self):
        profile = self.home / 'profile'
        source = profile / 'share/skills/example'
        source.mkdir(parents=True)
        (source / 'SKILL.md').touch()
        providers = {'work': {'driver': 'claudeAgent', 'config': {'homePath': '~/.claude-work'}}}
        for name in ('.claude-work', '.claude-work/skills'):
            conflict = self.home / name
            conflict.parent.mkdir(exist_ok=True)
            conflict.write_text('local')
            with self.assertRaisesRegex(SystemExit, 'Cannot install skills'):
                installer['install_skills'](self.home, profile, providers)
            self.assertEqual(conflict.read_text(), 'local')
            self.assertFalse((self.home / '.agents').exists())
            self.assertFalse((self.home / '.claude').exists())
            conflict.unlink()

    def test_harness_reconciles_only_the_target_home(self):
        profile = self.home / '.local/state/home-manager-agents/harness'
        command = profile / 'bin/agent-private-skills'
        command.parent.mkdir(parents=True)
        command.write_text('#!/bin/sh\ntest "$HOME" = "$TARGET_HOME"\n')
        command.chmod(0o700)
        with patch.dict(os.environ, HOME=str(self.home / 'other'), TARGET_HOME=str(self.home)), \
                patch.dict(installer['install_harness'].__globals__, build_profile=lambda *args: None):
            installer['install_harness'](self.home, {})

    def test_rex_preserves_a_broken_foreign_link(self):
        profile = self.home / 'profile'
        (profile / 'bin').mkdir(parents=True)
        (profile / 'bin/rex').touch()
        link = self.home / '.local/bin/rex'
        link.parent.mkdir(parents=True)
        link.symlink_to('previous')
        with self.assertRaisesRegex(SystemExit, 'existing Rex installation'):
            installer['setup_rex'](self.home, profile, {})
        self.assertEqual(link.readlink(), Path('previous'))

    def test_packaged_skills_can_move_profiles_or_be_retired_without_claiming_other_links(self):
        state = self.home / '.local/state/home-manager-agents'
        old, new = state / 'rex', state / 'harness'
        original = old / 'share/skills/demo'
        original.mkdir(parents=True)
        (original / 'SKILL.md').touch()
        installer['install_skills'](self.home, old, {})
        folder = self.home / '.agents/skills'
        (folder / 'alias').symlink_to(original)
        (folder / 'foreign').symlink_to(self.home / 'unrelated')
        moved = new / 'share/skills/demo'
        moved.parent.mkdir(parents=True)
        original.rename(moved)
        installer['install_skills'](self.home, new, {})
        self.assertTrue((folder / 'demo').samefile(moved))
        moved.rename(self.home / 'retired')
        installer['install_skills'](self.home, new, {})
        self.assertFalse((folder / 'demo').is_symlink())
        self.assertTrue((folder / 'alias').is_symlink())
        self.assertTrue((folder / 'foreign').is_symlink())

    def test_rex_installs_personal_service_and_leaves_an_existing_unit_running(self):
        profile = self.home / 'rex'
        (profile / 'bin').mkdir(parents=True)
        (profile / 'share/terminfo/x').mkdir(parents=True)
        (profile / 'share/terminfo/x/xterm-rex').touch()
        for helper in ('jq', 'tmux'):
            (profile / 'bin' / helper).touch()
        providers = {}
        for agent, driver in (('codex', 'codex'), ('claude', 'claudeAgent')):
            (self.home / f'.{agent}').mkdir()
            (self.home / f'.{agent}-work').mkdir()
            providers[agent] = {'driver': driver}
            providers[f'{agent}-work'] = {'driver': driver, 'config': {'homePath': f'~/.{agent}-work'}}
        cli = profile / 'bin/rex'
        cli.write_text('''#!/bin/sh
echo "$*" >> "$HOME/actions"
case "$1" in
  skill)
    case "$4" in
      codex) echo "$CODEX_HOME" >> "$HOME/profiles" ;;
      claude) echo "$CLAUDE_CONFIG_DIR" >> "$HOME/profiles" ;;
    esac ;;
  version) echo '{"rex_version":"1.0.2"}' ;;
  --autostart=false) echo '{"rex_version":"1.0.1"}' ;;
esac
''')
        cli.chmod(0o700)
        with patch.dict(os.environ, HOME=str(self.home)), patch('shutil.which', return_value=None):
            with patch('sys.stdout', new_callable=StringIO) as notices:
                installer['setup_rex'](self.home, profile, providers)
            self.assertIn('restart', notices.getvalue())
            unit = self.home / '.config/systemd/user/rex.service'
            unit.parent.mkdir(parents=True, exist_ok=True)
            unit.write_text('custom')
            installer['setup_rex'](self.home, profile, {})
        actions = (self.home / 'actions').read_text().splitlines()
        self.assertEqual(actions.count('server install'), 1)
        self.assertCountEqual((self.home / 'profiles').read_text().splitlines(),
                              [str(self.home / f'.{name}') for name in providers])
        for helper in ('jq', 'tmux'):
            self.assertTrue((self.home / '.local/bin' / helper).samefile(profile / 'bin' / helper))
        self.assertFalse(any('restart' in action or 'stop' in action for action in actions))
        self.assertTrue((self.home / '.local/bin/rex').samefile(cli))
        self.assertTrue((self.home / '.terminfo/x/xterm-rex').is_file())
        self.assertEqual(unit.read_text(), 'custom')

    def test_t3_uses_the_profile_even_with_a_standalone_codex_on_path(self):
        def build(args, **kwargs):
            profile = args[args.index('--out-link') + 1]
            (profile / 'bin').mkdir(parents=True)
            (profile / 'bin/codex').touch()
            (profile / 'share').mkdir()
            defaults = {'codex': {'driver': 'codex', 'config': {'binaryPath': 'codex'}}}
            (profile / 'share/t3-providers.json').write_text(json.dumps(defaults))

        standalone = self.home / '.local/bin/codex'
        standalone.parent.mkdir(parents=True)
        standalone.write_text('standalone')
        with patch.object(Path, 'home', return_value=self.home), patch('subprocess.run', build), \
                patch.dict(installer['main'].__globals__, install_rex=lambda home, providers: None,
                           install_harness=lambda home, providers: None):
            installer['main']()
        settings = json.loads((self.home / '.t3/userdata/settings.json').read_bytes())
        binary = settings['providerInstances']['codex']['config']['binaryPath']
        self.assertEqual(Path(binary), self.home / '.local/state/home-manager-agents/profile/bin/codex')
        self.assertEqual(standalone.read_text(), 'standalone')

    def test_isolated_accounts_share_instructions_but_keep_their_own_edits(self):
        profile = self.home / 'profile'
        (profile / 'bin').mkdir(parents=True)
        (self.home / 'AGENTS.md').touch()
        (self.home / '.claude').mkdir()
        (self.home / '.claude/CLAUDE.md').touch()
        accounts = {}
        for name, driver in [('codex-work', 'codex'), ('claude-work', 'claudeAgent')]:
            (profile / 'bin' / name).touch()
            accounts[name] = {'driver': driver, 'config': {'binaryPath': name, 'homePath': f'~/.{name}'}}
        install_commands(self.home, profile)
        prepare_profiles(self.home, profile, accounts)
        personal = self.home / '.claude/CLAUDE.md'
        private = self.home / '.claude-work/CLAUDE.md'
        self.assertTrue(private.samefile(personal))
        private.unlink()
        private.write_text('custom')
        prepare_profiles(self.home, profile, accounts)
        self.assertEqual(private.read_text(), 'custom')
        self.assertEqual(personal.read_text(), '')
        self.assertTrue((self.home / '.codex-work/AGENTS.md').samefile(self.home / 'AGENTS.md'))
        for name in accounts:
            self.assertEqual((self.home / f'.{name}').stat().st_mode & 0o777, 0o700)

    def test_refuses_a_shared_login_directory_or_unrelated_launcher(self):
        config = {'binaryPath': 'codex-work', 'homePath': '~/.codex-work'}
        accounts = {'work': {'driver': 'codex', 'config': config}}
        profile = self.home / 'profile'
        (profile / 'bin').mkdir(parents=True)
        (profile / 'bin/codex-work').touch()
        command = self.home / '.local/bin/codex-work'
        command.parent.mkdir(parents=True)
        command.touch()
        directory = self.home / '.codex-work'
        directory.symlink_to('.codex')
        with self.assertRaisesRegex(SystemExit, 'Cannot isolate'):
            prepare_profiles(self.home, profile, accounts)
        directory.unlink()
        with self.assertRaisesRegex(SystemExit, 'conflicts'):
            prepare_profiles(self.home, profile, accounts)

    def test_keeps_user_settings_and_disabled_providers_across_installs(self):
        settings = self.home / 'settings.json'
        defaults = {name: {'driver': name, 'enabled': True}
                    for name in ('codex', 'claudeAgent', 'antigravity')}
        original = {
            'environmentName': 'Development',
            'favorites': [{'provider': 'codex', 'model': 'test'}],
            'providers': {'codex': {'enabled': False}},
            'providerInstances': {'claudeAgent': {'driver': 'claudeAgent', 'enabled': False}},
        }
        settings.write_text(json.dumps(original))
        add_providers(settings, defaults)
        expected = json.loads(settings.read_bytes())
        self.assertEqual(expected['providerInstances'].pop('antigravity'), defaults['antigravity'])
        self.assertEqual(expected, original)
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        inode = settings.stat().st_ino
        add_providers(settings, defaults)
        self.assertEqual(settings.stat().st_ino, inode)

    def test_refuses_to_replace_managed_settings(self):
        settings = self.home / 'settings.json'
        settings.symlink_to('managed-elsewhere')
        with self.assertRaises(SystemExit):
            add_providers(settings, {})
        self.assertTrue(settings.is_symlink())

    def test_opencode_respects_an_existing_jsonc_file(self):
        directory = self.home / '.config/opencode'
        directory.mkdir(parents=True)
        config = directory / 'opencode.jsonc'
        config.write_text('{}')
        defaults = self.home / 'opencode.json'
        defaults.write_text('{}')
        configure_opencode(directory, defaults)
        self.assertFalse((directory / 'opencode.json').exists())
        config.unlink()
        configure_opencode(directory, defaults)
        self.assertTrue((directory / 'opencode.json').samefile(defaults))


if __name__ == '__main__':
    unittest.main()
