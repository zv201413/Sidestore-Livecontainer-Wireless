#!/usr/bin/env python3
"""Prompt for your own credentials and run the compiled signer without a password argument."""
import argparse
import getpass
import os
from pathlib import Path
import subprocess
import sys

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--tool', default=str(Path(__file__).resolve().parents[1] / 'downloads/isidecli-linux-x86_64'))
p.add_argument('--ipa', required=True)
p.add_argument('--output', required=True, help='New .app directory, preferably under private/')
p.add_argument('--udid', required=True)
p.add_argument('--team-id', required=True)
p.add_argument('--device-name', default='My iPad')
p.add_argument('--anisette-server', default='ani.iloader.app')
p.add_argument('--use-saved-iloader-account', action='store_true', help='Read only this Apple ID password from your local iLoader keyring')
a = p.parse_args()
if not Path(a.ipa).is_file() or Path(a.output).exists() or Path(a.output).suffix != '.app':
    p.error('Provide an existing IPA and a new output path ending in .app')
env = os.environ.copy()
env['APPLE_ID'] = input('Apple ID used to sign the existing LC: ').strip()
if not env['APPLE_ID']:
    p.error('Apple ID cannot be empty')
env['EXPECTED_TEAM_ID'] = a.team_id
env.pop('APPLE_PASSWORD', None)
if not a.use_saved_iloader_account:
    env['APPLE_PASSWORD'] = getpass.getpass('Apple account password: ')
command = [a.tool, '-L', 'warn', 'sign', a.ipa, '--output', a.output,
           '--udid', a.udid, '--device-name', a.device_name, '--register-device',
           '--anisette-server', a.anisette_server]
if a.use_saved_iloader_account:
    command.append('--use-saved-iloader-account')
sys.exit(subprocess.run(command, env=env).returncode)
