#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if command -v uv >/dev/null 2>&1; then
  exec uv run --python 3.13 --with 'pymobiledevice3==11.12.0' --with 'asn1crypto==1.5.1' python scripts/desktop.py
fi
exec python3 scripts/desktop.py
