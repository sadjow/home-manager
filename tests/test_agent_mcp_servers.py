from pathlib import Path
import json
import os
import subprocess
import tempfile
import unittest


SERVER_URL = 'https://mcp.example.test/mcp'
SERVER_ENTRY = {'type': 'http', 'url': SERVER_URL}
STATE_FILES = ['.claude.json', '.claude-isolated/.claude.json']


class ClaudeCodeOnlyServerTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.home = Path(self.temporary.name)

    def reconcile(self):
        return subprocess.run(
            ['bash', 'scripts/reconcile-agent-mcp-servers', '--claude-code-only',
             'signed-in', SERVER_URL, *STATE_FILES],
            env={**os.environ, 'HOME': str(self.home)},
            capture_output=True, text=True,
        )

    def test_adds_the_server_to_every_claude_code_profile(self):
        existing_state = {
            'theme': 'dark',
            'mcpServers': {'other': {'type': 'http', 'url': 'https://other.example.test'}},
        }
        (self.home / STATE_FILES[0]).write_text(json.dumps(existing_state))

        result = self.reconcile()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads((self.home / STATE_FILES[0]).read_text()), {
            'theme': 'dark',
            'mcpServers': {**existing_state['mcpServers'], 'signed-in': SERVER_ENTRY},
        })
        self.assertEqual(json.loads((self.home / STATE_FILES[1]).read_text()),
                         {'mcpServers': {'signed-in': SERVER_ENTRY}})
        for state_file in STATE_FILES:
            self.assertEqual((self.home / state_file).stat().st_mode & 0o777, 0o600)

    def test_writes_no_configuration_for_other_agents(self):
        result = self.reconcile()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(path.name for path in self.home.iterdir()),
                         ['.claude-isolated', '.claude.json'])


if __name__ == '__main__':
    unittest.main()
