"""Verify the four installers and their separate SHA256 manifests."""
from pathlib import Path
import sys
from package_installers import INSTALLERS, checksum


def validate(directory):
    directory = Path(directory)
    expected = set()
    for platform, name in INSTALLERS.items():
        manifest = f'SHA256SUMS-installers-{platform}.txt'
        expected.update((name, manifest))
        entries = (directory / manifest).read_text(encoding='utf-8').splitlines()
        if len(entries) != 1 or entries[0].split('  ', 1) != [checksum(directory / name), name]:
            raise ValueError(f'Invalid or mismatched installer checksum: {manifest}')
        if not (directory / name).stat().st_size:
            raise ValueError(f'Empty installer: {name}')
        print(f'Verified installer and SHA256: {platform}')
    actual = {path.name for path in directory.iterdir()}
    if actual != expected:
        raise ValueError(f'Unexpected installer release files: {sorted(actual ^ expected)}')


if __name__ == '__main__':
    validate(Path(sys.argv[1]))
