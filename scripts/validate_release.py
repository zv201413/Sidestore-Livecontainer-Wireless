"""Check the complete native download set before publishing a GitHub release."""
import hashlib
from pathlib import Path
import sys

PLATFORMS = ('linux-x86_64', 'windows-x86_64', 'macos-arm64', 'macos-x86_64')


def validate(directory):
    expected = set()
    for platform in PLATFORMS:
        windows = platform.startswith('windows')
        files = {
            f'LCWireless-{platform}' + ('.zip' if windows else '.tar.gz'),
            f'isidecli-{platform}' + ('.exe' if windows else ''),
        }
        manifest = f'SHA256SUMS-{platform}.txt'
        expected.update(files | {manifest})
        entries = {}
        for line in (directory / manifest).read_text(encoding='utf-8').splitlines():
            digest, name = line.split('  ', 1)
            if name not in files or name in entries:
                raise ValueError(f'{manifest}: unexpected or duplicate file {name}')
            entries[name] = digest
        if entries.keys() != files:
            raise ValueError(f'{manifest}: incomplete download set')
        for name, digest in entries.items():
            with (directory / name).open('rb') as file:
                actual = hashlib.file_digest(file, 'sha256').hexdigest()
            if actual != digest:
                raise ValueError(f'Checksum mismatch: {name}')
        print(f'Verified {platform}: desktop package, signer and SHA256')
    actual = {p.name for p in directory.iterdir()}
    if actual != expected:
        raise ValueError(f'Unexpected release files: {sorted(actual ^ expected)}')


if __name__ == '__main__':
    validate(Path(sys.argv[1]))
