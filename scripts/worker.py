"""Console worker bundled behind the native GUI; Windows GUI has no console streams."""
import json
import subprocess
import sys
from desktop import emit, signer_path, worker

if '--self-test' in sys.argv:
    result = subprocess.run([str(signer_path()), '--version'], check=True, capture_output=True, text=True)
    login_help = subprocess.run([str(signer_path()), 'auth', 'login', '--help'],
                                check=True, capture_output=True, text=True)
    if '--verify-only' not in login_help.stdout:
        raise RuntimeError('Bundled signer does not support account verification')
    print(json.dumps({'bundled_signer': result.stdout.strip()}), flush=True)
else:
    try:
        worker()
    except Exception as exc:
        emit('error', text=f'{type(exc).__name__}: {exc}')
        sys.exit(1)
