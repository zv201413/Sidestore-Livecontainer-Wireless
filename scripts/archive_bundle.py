"""Create one ZIP format for desktop downloads, preserving Unix modes and links."""
from pathlib import Path
import os
import zipfile


def zip_bundle(bundle: Path, archive: Path):
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as output:
        for path in (bundle, *sorted(bundle.rglob('*'))):
            name = path.relative_to(bundle.parent).as_posix()
            if path.is_symlink():
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = (path.lstat().st_mode & 0xffff) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                output.writestr(info, os.readlink(path).encode('utf-8'))
            else:
                output.write(path, name)
