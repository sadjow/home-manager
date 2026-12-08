import argparse
import tomllib
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('recorded', type=Path)
parser.add_argument('--trusted', action='append', required=True)
parser.add_argument('caller_arguments', nargs='*')
expected = parser.parse_args()

arguments = expected.recorded.read_text().splitlines()
profile_options, trust_option, passed_on = arguments[:2], arguments[2:4], arguments[4:]

assert profile_options == ['-c', 'profile_option="kept"'], arguments
assert trust_option[0] == '-c', arguments
assert tomllib.loads(trust_option[1]) == {
    'projects': {folder: {'trust_level': 'trusted'} for folder in expected.trusted}
}, (trust_option[1], expected.trusted)
assert passed_on == expected.caller_arguments, arguments
