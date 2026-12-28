import argparse
import tomllib
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('recorded', type=Path)
trust = parser.add_mutually_exclusive_group(required=True)
trust.add_argument('--trusted', action='append')
trust.add_argument('--untrusted', action='append')
parser.add_argument('caller_arguments', nargs='*')
expected = parser.parse_args()

arguments = expected.recorded.read_text().splitlines()
trust_option, passed_on = arguments[:2], arguments[2:]

assert trust_option[0] == '-c', arguments
level = 'trusted' if expected.trusted else 'untrusted'
folders = expected.trusted or expected.untrusted
assert tomllib.loads(trust_option[1]) == {
    'projects': {folder: {'trust_level': level} for folder in folders}
}, (trust_option[1], level, folders)
assert passed_on == expected.caller_arguments, arguments
