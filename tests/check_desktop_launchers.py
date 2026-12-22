import argparse
import json
from pathlib import Path
import plistlib
import subprocess
import tempfile

RECORDER = '''#!/bin/sh
printf '%s\\n' "${CLAUDE_CONFIG_DIR-}" "${CODEX_HOME-}" "$@"
'''
PROFILE_VARIABLES = {'Claude': 'CLAUDE_CONFIG_DIR', 'ChatGPT': 'CODEX_HOME'}

parser = argparse.ArgumentParser()
parser.add_argument('launchers', type=Path)
launchers = json.loads(parser.parse_args().launchers.read_text())


def start_script(package):
    (application,) = package.glob('Applications/*.app')
    contents = application / 'Contents'
    info = plistlib.loads((contents / 'Info.plist').read_bytes())
    return (contents / 'MacOS' / info['CFBundleExecutable']).read_text()


def recorded_start(launcher, directory):
    product = launcher['product']
    installed = f'/Applications/{product}.app/Contents/MacOS/{product}'
    script = start_script(Path(launcher['package']))
    assert script.count(installed) == 1, (installed, script)

    recorder = directory / 'recorder'
    recorder.write_text(RECORDER)
    recorder.chmod(0o755)
    redirected = directory / 'launcher'
    # Running the script unchanged would open the real desktop app.
    redirected.write_text(script.replace(installed, str(recorder)))
    redirected.chmod(0o755)

    home = directory / 'home'
    home.mkdir()
    output = subprocess.run(
        [redirected], env={'HOME': str(home)}, check=True, capture_output=True, text=True
    ).stdout
    claude_config, codex_home, *arguments = output.splitlines()
    return home, {'CLAUDE_CONFIG_DIR': claude_config, 'CODEX_HOME': codex_home}, arguments


assert launchers, 'No desktop launcher was built.'
for launcher in launchers:
    product, organization = launcher['product'], launcher['organization']
    with tempfile.TemporaryDirectory() as directory:
        home, variables, arguments = recorded_start(launcher, Path(directory))
        data_folder = home / 'Library/Application Support' / f'{product}-{organization}'
        assert arguments == [f'--user-data-dir={data_folder}'], (launcher, arguments)
        assert variables == {
            variable: str(home / launcher['profileDirectory']) if variable == PROFILE_VARIABLES[product] else ''
            for variable in PROFILE_VARIABLES.values()
        }, (launcher, variables)
