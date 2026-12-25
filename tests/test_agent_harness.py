import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

import yaml


CLI = Path(__file__).resolve().parents[1] / 'scripts/agent-harness'


def put(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def skill(name):
    return f'---\nname: {name}\ndescription: Run {name}\n---\nFollow the checklist.\n'


class HarnessTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.home), GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL=os.devnull, PYTHONPATH=str(Path(yaml.__file__).parents[1]))
        self.project = self.home / 'project'
        self.catalog = self.home / 'org'
        self.catalog.mkdir()
        self.manifest = self.project / '.agents/catalog.json'
        self.agents = self.project / 'AGENTS.md'
        put(self.agents, '# Local\n\nRead docs/testing.md.\n')
        self.private = self.home / '.config/skills-private/skills'

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.catalog, env=self.env, text=True).strip()

    def pin(self, entries):
        put(self.catalog / 'catalog.json', '{"catalog":"example/workflows"}')
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture')
        self.selection = dict(catalog='example/workflows', revision=self.git('rev-parse', 'HEAD'), skills=entries)
        self.select(entries)

    def select(self, entries):
        self.selection['skills'] = entries
        put(self.manifest, json.dumps(self.selection))

    def cli(self, *args, error=False):
        result = subprocess.run([sys.executable, CLI, *args], cwd=self.project,
                                env=self.env, text=True, capture_output=True)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_pinned_team_snapshot_works_without_its_catalog(self):
        source = self.catalog / 'skills/example-test'
        put(source / 'SKILL.md', skill('example-test'))
        put(source / 'references/test.md', 'approved')
        put(source / 'unselected.md', 'out of scope')
        self.pin({'example-test': {'mode': 'auto', 'files': ['references/test.md']}})
        (source / 'SKILL.md').write_text('unreviewed')
        self.cli('sync', self.catalog)
        path = self.project / '.agents/skills/example-test'
        self.assertIn('Follow the checklist.', (path / 'SKILL.md').read_text())
        self.assertEqual((path / 'references/test.md').read_text(), 'approved')
        self.assertFalse((path / 'unselected.md').exists())
        self.assertTrue((self.project / '.claude/skills/example-test').samefile(path))
        self.assertEqual((self.project / 'CLAUDE.md').read_text(), '@AGENTS.md\n')
        self.assertIn('Read docs/testing.md.', self.agents.read_text())
        self.assertNotIn(str(self.home), (self.project / '.agents/catalog.lock.json').read_text())
        self.cli('sync', self.catalog)
        self.catalog.rename(self.home / 'unavailable')
        self.cli('check')
        (path / 'references/test.md').write_text('changed')
        self.cli('check', error=True)

    def test_routes_have_one_owner_and_removing_a_selection_preserves_local_guidance(self):
        self.agents.chmod(0o600)
        put(self.catalog / 'instructions/voice.md', 'Always include the result.')
        for name in ('example-deploy', 'example-css', 'example-review'):
            put(self.catalog / f'skills/{name}/SKILL.md', skill(name))
        self.pin({'voice': {'mode': 'always'}, 'example-deploy': {'mode': 'manual'},
                  'example-css': {'mode': 'paths', 'paths': ['ui/**/*.css']},
                  'example-review': {'mode': 'action', 'when': 'reviewing a PR'},
                  'never-copied': {'mode': 'off'}})
        self.cli('sync', self.catalog)
        self.cli('sync', self.catalog)
        self.cli('check')
        self.assertEqual(self.agents.stat().st_mode & 0o777, 0o600)
        instructions = self.agents.read_text()
        self.assertEqual(instructions.count('Always include the result.'), 1)
        self.assertIn('ui/**/*.css', instructions)
        self.assertIn('reviewing a PR', instructions)
        self.assertNotIn('example-deploy', instructions)
        self.assertNotIn('never-copied', instructions)
        skills = self.project / '.agents/skills'
        deploy = skills / 'example-deploy'
        self.assertEqual(yaml.safe_load((deploy / 'agents/openai.yaml').read_text())['policy'],
                         {'allow_implicit_invocation': False})
        self.assertIn('disable-model-invocation: true', (deploy / 'SKILL.md').read_text())
        css = (skills / 'example-css/SKILL.md').read_text()
        self.assertEqual(yaml.safe_load(css.split('---')[1])['paths'], ['ui/**/*.css'])
        self.agents.write_text(instructions.replace('Always include', 'Never include'))
        self.cli('check', error=True)
        self.cli('sync', self.catalog, error=True)
        self.agents.write_text(instructions + '\n## Keep me\n')
        self.select({})
        self.cli('check', error=True)
        self.cli('sync', self.catalog)
        self.cli('check')
        self.assertFalse((deploy / 'SKILL.md').exists())
        self.assertFalse((self.project / '.claude/skills/example-css').is_symlink())
        self.assertFalse((skills / 'never-copied').exists())
        self.assertIn('Keep me', self.agents.read_text())
        self.assertNotIn('Always include', self.agents.read_text())

    def test_check_requires_instruction_block_when_selected_and_rejects_stale_routes(self):
        put(self.catalog / 'instructions/voice.md', 'Include the result.')
        self.pin({'voice': {'mode': 'always'}})
        original = self.agents.read_text()
        self.cli('sync', self.catalog)
        lock = self.project / '.agents/catalog.lock.json'
        data = json.loads(lock.read_bytes())
        instructions = self.agents.read_text()
        self.agents.write_text(original)
        lock.write_text(json.dumps({k: v for k, v in data.items() if k != 'instructions'}))
        self.cli('check', error=True)
        self.select({})
        self.agents.write_text(instructions)
        data['selection'] = self.selection
        lock.write_text(json.dumps(data))
        self.cli('check', error=True)

    def test_reversed_markers_at_end_are_preserved_for_manual_review(self):
        put(self.catalog / 'instructions/voice.md', 'Include the result.')
        self.pin({'voice': {'mode': 'always'}})
        original = '<!-- agent-harness:end -->\n<!-- agent-harness:begin -->'
        self.agents.write_text(original)
        self.cli('sync', self.catalog, error=True)
        self.assertEqual(self.agents.read_text(), original)

    def test_private_trials_and_zip_include_only_explicit_files_outside_repositories(self):
        draft = self.private / 'my-test'
        put(draft / 'SKILL.md', skill('my-test').replace('name:', 'disable-model-invocation: true\nname:'))
        put(draft / 'references/check.md', 'ok')
        put(draft / 'references/notes.md', 'unselected')
        lab = self.home / 'trial'
        self.cli('trial', 'my-test', lab, '--include', 'references/check.md')
        self.assertEqual(lab.stat().st_mode & 0o777, 0o700)
        package = lab / '.claude/skills/my-test'
        self.assertEqual((package / 'references/check.md').read_text(), 'ok')
        self.assertFalse((package / 'references/notes.md').exists())
        self.assertFalse((self.project / '.agents').exists())
        self.assertFalse((self.home / '.agents').exists())
        self.cli('trial', 'my-test', lab, error=True)
        self.cli('trial', 'my-test', self.home / '.agents/skills/accidental', error=True)
        archive = self.home / 'personal.zip'
        self.cli('claude-zip', 'my-test', archive, '--include', 'references/check.md')
        self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
        with zipfile.ZipFile(archive) as bundle:
            self.assertEqual(set(bundle.namelist()), {'my-test/SKILL.md', 'my-test/references/check.md'})
            self.assertNotIn(b'disable-model-invocation', bundle.read('my-test/SKILL.md'))
        (self.project / '.git').mkdir()
        self.cli('claude-zip', 'my-test', self.project / 'leak.zip', error=True)
        self.cli('trial', 'my-test', self.project / 'leak', error=True)
        (draft / 'references/link.md').symlink_to(draft / 'references/notes.md')
        self.cli('trial', 'my-test', self.home / 'bad', '--include', 'references/link.md', error=True)
        self.assertFalse((self.home / 'bad').exists())
        self.assertFalse((self.project / 'leak.zip').exists())

    def test_private_plugin_is_a_separate_owner_only_archive_with_both_policies(self):
        draft = self.private / 'demo'
        put(draft / 'SKILL.md', skill('demo'))
        put(draft / 'references/check.md', 'selected')
        put(draft / 'references/skip.md', 'unselected')
        put(draft / 'agents/openai.yaml', 'interface:\n  display_name: Demo\n')
        args = ['--include', 'references/check.md', '--include', 'agents/openai.yaml']
        path = self.home / 'demo.zip'
        self.cli('plugin-zip', 'demo', path, *args)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with zipfile.ZipFile(path) as archive:
            manifest = '.claude-plugin/plugin.json'
            self.assertEqual(set(archive.namelist()), {
                manifest, 'skills/demo/SKILL.md', 'skills/demo/agents/openai.yaml',
                'skills/demo/references/check.md'})
            self.assertEqual(json.loads(archive.read(manifest))['version'], '0.1.0')
            self.assertIn(b'disable-model-invocation: true', archive.read('skills/demo/SKILL.md'))
            adapter = yaml.safe_load(archive.read('skills/demo/agents/openai.yaml'))
            self.assertFalse(adapter['policy']['allow_implicit_invocation'])
            self.assertEqual(adapter['interface']['display_name'], 'Demo')
        self.cli('plugin-zip', 'demo', path, error=True)
        auto = self.home / 'auto.zip'
        self.cli('plugin-zip', 'demo', auto, '--mode', 'auto', error=True)
        self.cli('plugin-zip', 'demo', auto, '--mode', 'auto', '--version', '0.2.0', *args)
        with zipfile.ZipFile(auto) as archive:
            self.assertNotIn(b'disable-model-invocation', archive.read('skills/demo/SKILL.md'))
        (self.project / '.git').mkdir()
        self.cli('plugin-zip', 'demo', self.project / 'demo.zip', error=True)
        self.cli('plugin-zip', 'demo', self.home / 'bad.zip', '--version', 'bad', error=True)

    def test_refresh_is_host_local_checks_sources_and_preserves_client_opt_out(self):
        fake = self.home / 'bin/codex'
        put(fake, f'''#!{sys.executable}
import json, os, sys
from pathlib import Path
root = Path(os.environ["CODEX_HOME"])
assert sys.argv[1:3] == ["plugin", "marketplace"]
assert sys.argv[-1] == "--json"
if sys.argv[3] == "list":
    print(json.dumps(dict(marketplaces=[dict(name="chosen", marketplaceSource=dict(
        sourceType="git", source="https://github.com/example/catalog.git"))])))
else:
    assert sys.argv[3:5] == ["upgrade", "chosen"]
    (root / "called").touch()
    print(json.dumps(dict(selectedMarketplaces=["chosen"], upgradedRoots=[],
                          errors=["failed"] if (root / "fail").exists() else [])))
''')
        fake.chmod(0o700)
        self.env['PATH'] = str(fake.parent) + os.pathsep + self.env['PATH']
        default = self.home / '.codex'
        work = self.home / '.codex-work'
        default.mkdir()
        work.mkdir()
        self.env['CODEX_HOME'] = str(default)
        config = self.home / '.config/agent-harness/plugin-updates'
        chosen = 'codex-work chosen https://github.com/example/catalog.git\n'
        self.cli('update-plugins')
        self.assertFalse((default / 'called').exists())
        for bad in (chosen, chosen.replace('codex-work', '../outside'),
                    chosen.replace('codex-work', 'codex').replace('example', 'other'),
                    chosen.replace('chosen', 'unknown')):
            put(config, chosen + bad)
            self.cli('update-plugins', error=True)
            self.assertFalse((work / 'called').exists())
        put(config, chosen)
        self.cli('update-plugins')
        self.assertTrue((work / 'called').exists())
        self.assertFalse((default / 'called').exists())
        (work / 'fail').touch()
        self.cli('update-plugins', error=True)
        put(config, '# opted out\n')
        self.cli('update-plugins')

    def test_trial_cannot_create_a_missing_profile_or_skills_directory(self):
        put(self.private / 'demo/SKILL.md', skill('demo'))
        for folder in ('.agents', '.codex-work', '.claude', 'skills'):
            with self.subTest(folder=folder):
                self.cli('trial', 'demo', self.home / folder, error=True)
                self.assertFalse((self.home / folder).exists())

    def test_private_trial_files_are_owner_only_including_executables(self):
        put(self.private / 'demo/SKILL.md', skill('demo'))
        script = self.private / 'demo/scripts/example.sh'
        put(script, 'echo test')
        script.chmod(0o700)
        lab = self.home / 'lab'
        self.cli('trial', 'demo', lab, '--include', 'scripts/example.sh')
        package = lab / '.agents/skills/demo'
        self.assertEqual((package / 'SKILL.md').stat().st_mode & 0o777, 0o600)
        self.assertEqual((package / 'scripts/example.sh').stat().st_mode & 0o777, 0o700)

    def test_refresh_preserves_restricted_execute_permissions(self):
        put(self.catalog / 'skills/demo/SKILL.md', skill('demo'))
        script = self.catalog / 'skills/demo/scripts/example.sh'
        put(script, 'echo test')
        script.chmod(0o755)
        self.pin({'demo': {'mode': 'auto', 'files': ['scripts/example.sh']}})
        self.cli('sync', self.catalog)
        installed = self.project / '.agents/skills/demo/scripts/example.sh'
        installed.chmod(0o700)
        script.write_text('echo updated')
        self.pin(self.selection['skills'])
        self.cli('sync', self.catalog)
        self.assertEqual(installed.read_text(), 'echo updated')
        self.assertEqual(installed.stat().st_mode & 0o777, 0o700)

    def test_preflight_rejects_linked_parents_local_edits_and_private_or_wrong_catalogs(self):
        put(self.catalog / 'skills/example/SKILL.md', skill('example'))
        self.pin({'example': {'mode': 'auto'}})
        (self.project / '.claude').symlink_to(self.home)
        self.cli('sync', self.catalog, error=True)
        self.assertFalse((self.project / '.agents/skills').exists())
        (self.project / '.claude').unlink()
        put(self.project / 'CLAUDE.md', 'Keep my instructions')
        self.cli('sync', self.catalog, error=True)
        put(self.project / 'CLAUDE.md', '@AGENTS.md\nKeep my instructions')
        self.cli('sync', self.catalog)
        local = self.project / '.agents/skills/example/SKILL.md'
        local.write_text('local override')
        self.select({})
        self.cli('sync', self.catalog, error=True)
        self.assertEqual(local.read_text(), 'local override')
        local.write_text(skill('example'))
        self.selection['catalog'] = 'other/workflows'
        self.select({})
        self.cli('sync', self.catalog, error=True)
        self.selection['catalog'] = 'example/workflows'
        self.select({})
        self.private.parent.parent.mkdir(parents=True, exist_ok=True)
        self.catalog.rename(self.private.parent)
        self.cli('sync', self.private.parent, error=True)
        self.assertTrue(local.exists())

    def test_conflicting_parent_leaves_no_partial_sync(self):
        put(self.catalog / 'skills/demo/SKILL.md', skill('demo'))
        self.pin({'demo': {'mode': 'auto'}})
        conflict = self.project / '.claude/skills'
        put(conflict, 'local')
        self.cli('sync', self.catalog, error=True)
        self.assertFalse((self.project / '.agents/skills/demo/SKILL.md').exists())
        conflict.unlink()
        self.cli('sync', self.catalog)

    def test_no_implicit_activation_or_unmanaged_override(self):
        put(self.catalog / 'skills/demo/SKILL.md', skill('demo'))
        put(self.catalog / 'skills/demo/agents/openai.yaml', 'policy:\n  allow_implicit_invocation: false\n')
        self.pin({'demo': {'mode': 'auto'}})
        self.cli('sync', self.catalog, error=True)
        self.select({'demo': {'mode': 'manual', 'files': ['agents/openai.yaml']}})
        self.cli('sync', self.catalog)
        self.select({'demo': {'mode': 'off'}})
        self.cli('sync', self.catalog)
        put(self.project / '.agents/skills/demo/SKILL.md', skill('demo'))
        self.cli('check', error=True)
        self.cli('sync', self.catalog, error=True)
        self.assertTrue((self.project / '.agents/skills/demo/SKILL.md').exists())

    def test_manual_requires_user_invocation_and_auto_rejects_unmanaged_policy(self):
        put(self.catalog / 'skills/demo/SKILL.md', skill('demo').replace('name:', 'user-invocable: false\nname:'))
        self.pin({'demo': {'mode': 'manual'}})
        self.cli('sync', self.catalog, error=True)
        self.select({'demo': {'mode': 'auto'}})
        self.cli('sync', self.catalog)
        put(self.project / '.agents/skills/demo/agents/openai.yaml', 'policy: {}')
        self.cli('check', error=True)
        self.cli('sync', self.catalog, error=True)

    def test_selected_activation_mode_owns_claude_path_filters(self):
        scoped = skill('demo').replace('name:', 'paths: ["old/*"]\nname:')
        put(self.catalog / 'skills/demo/SKILL.md', scoped)
        self.pin({'demo': {'mode': 'paths', 'paths': ['new/*']}})
        self.cli('sync', self.catalog)
        installed = self.project / '.agents/skills/demo/SKILL.md'
        self.assertIn('new/*', installed.read_text())
        for spec in ({'mode': 'auto'}, {'mode': 'action', 'when': 'editing a page'}, {'mode': 'manual'}):
            with self.subTest(mode=spec['mode']):
                self.select({'demo': spec})
                self.cli('sync', self.catalog)
                self.assertNotIn('paths:', installed.read_text())
                self.cli('check')
        put(self.private / 'demo/SKILL.md', scoped)
        lab = self.home / 'lab'
        self.cli('trial', 'demo', lab)
        self.assertNotIn('paths:', (lab / '.agents/skills/demo/SKILL.md').read_text())

    def test_trial_reports_omitted_adapter_and_keeps_explicit_metadata(self):
        put(self.private / 'demo/SKILL.md', skill('demo'))
        adapter = self.private / 'demo/agents/openai.yaml'
        put(adapter, 'interface:\n  display_name: Demo\n')
        result = self.cli('trial', 'demo', self.home / 'minimal')
        self.assertIn('--include agents/openai.yaml', result.stderr)
        lab = self.home / 'full'
        self.cli('trial', 'demo', lab, '--include', 'agents/openai.yaml')
        fields = yaml.safe_load((lab / '.agents/skills/demo/agents/openai.yaml').read_text())
        self.assertEqual(fields['interface']['display_name'], 'Demo')
        self.assertFalse(fields['policy']['allow_implicit_invocation'])
        adapter.unlink()
        adapter.symlink_to('missing')
        self.cli('trial', 'demo', self.home / 'broken', '--mode', 'auto', error=True)
        self.assertFalse((self.home / 'broken').exists())


if __name__ == '__main__':
    unittest.main()
