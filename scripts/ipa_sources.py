"""Official IPA choices and local/URL input shared by the GUI and worker."""
from pathlib import Path
import json
import plistlib
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import zipfile


# Resolve SideKite at install time because its IPA asset name changes by release.
SIDEKITE_LATEST = 'https://github.com/zhosix/sidekite/releases/latest'
SIDEKITE_RELEASE_API = 'https://api.github.com/repos/zhosix/sidekite/releases/latest'


IPA_PRESETS = {
    'sidestore-stable': ('SideStore\n稳定版',
                         'https://github.com/SideStore/SideStore/releases/latest/download/SideStore.ipa', 'sidestore'),
    'sidestore-nightly': ('SideStore\nNightly',
                          'https://github.com/SideStore/SideStore/releases/download/nightly/SideStore.ipa', 'sidestore'),
    'lc-stable': ('LiveContainer + SideStore\n稳定版',
                  'https://github.com/LiveContainer/LiveContainer/releases/latest/download/LiveContainer+SideStore.ipa', 'livecontainer'),
    'lc-nightly': ('LiveContainer + SideStore\nNightly',
                   'https://github.com/LiveContainer/LiveContainer/releases/download/nightly/LiveContainer+SideStore.ipa', 'livecontainer'),
    'sidekite-stable': ('SideKite\n最新版', SIDEKITE_LATEST, 'sidekite'),
}


def resolve_ipa_source(source, stage=lambda text: None):
    """Resolve the SideKite preset to the latest official release's IPA asset."""
    if source != SIDEKITE_LATEST:
        return source
    stage('正在查询 SideKite 最新正式版…')
    request = Request(SIDEKITE_RELEASE_API, headers={
        'User-Agent': 'LCWireless', 'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    })
    try:
        with urlopen(request, timeout=60) as response:
            release = json.load(response)
    except HTTPError as exc:
        if exc.code in (403, 429):
            raise ValueError('GitHub API 请求受限，请稍后重试，或手动填写 SideKite IPA 下载直链。') from exc
        raise ValueError('无法查询 SideKite 最新版，请稍后重试，或手动填写 IPA 下载直链。') from exc
    except (URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError('无法查询 SideKite 最新版，请检查网络后重试，或手动填写 IPA 下载直链。') from exc
    assets = release.get('assets') if isinstance(release, dict) else None
    if not isinstance(assets, list):
        raise ValueError('SideKite 发布信息无效，请稍后重试。')
    ipas = [asset for asset in assets if isinstance(asset, dict)
            and isinstance(asset.get('name'), str) and asset['name'].lower().endswith('.ipa')]
    if len(ipas) != 1:
        raise ValueError('SideKite 最新发布未提供唯一的 IPA，请在官方发布页选择后填写 IPA 下载直链。')
    url = ipas[0].get('browser_download_url')
    parsed = urlsplit(url) if isinstance(url, str) else None
    if parsed is None or parsed.scheme not in ('http', 'https') or not parsed.hostname:
        raise ValueError('SideKite 最新发布的 IPA 下载地址无效。')
    version = release.get('tag_name') or '最新正式版'
    stage(f'已选择 SideKite {version}：{ipas[0]["name"]}')
    return url


def ipa_info(path):
    """Read only the main app's metadata, never an extension or nested app."""
    try:
        with zipfile.ZipFile(path) as archive:
            candidates = [name for name in archive.namelist()
                          if len(name.split('/')) == 3 and name.startswith('Payload/')
                          and name.split('/')[1].endswith('.app') and name.endswith('/Info.plist')]
            if len(candidates) != 1:
                raise ValueError('IPA 必须包含唯一的 Payload/*.app/Info.plist。')
            if archive.getinfo(candidates[0]).file_size > 1024 * 1024:
                raise ValueError('IPA 的 Info.plist 过大。')
            info = plistlib.loads(archive.read(candidates[0]))
            if (not isinstance(info, dict) or not isinstance(info.get('CFBundleIdentifier'), str)
                    or not info['CFBundleIdentifier']):
                raise ValueError('IPA 缺少应用 Bundle ID。')
            return info
    except (zipfile.BadZipFile, plistlib.InvalidFileException, KeyError, RuntimeError) as exc:
        raise ValueError('无效的 IPA 文件；请使用 IPA 直链，不能填写发布页面链接。') from exc


def app_family(info):
    bundle_id = info['CFBundleIdentifier']
    name = (bundle_id + ' ' + str(info.get('CFBundleName', ''))).lower()
    for family in ('livecontainer', 'sidestore', 'sidekite'):
        if family in name:
            return family
    return bundle_id


def source_family(source):
    for _, url, family in IPA_PRESETS.values():
        if source == url:
            return family
    try:
        path = Path(source).expanduser()
        if path.is_file():
            return app_family(ipa_info(path))
    except (OSError, ValueError):
        pass
    return 'livecontainer'


def prepare_ipa(source, directory, stage=lambda text: None):
    """Download into this task's directory, or validate an existing local IPA."""
    source = source.strip()
    parsed = urlsplit(source)
    if parsed.scheme.lower() not in ('http', 'https'):
        if '://' in source:
            raise ValueError('IPA 下载链接必须使用 HTTP 或 HTTPS。')
        path = Path(source).expanduser()
        if not path.is_file():
            raise ValueError('IPA 文件不存在；请选择本地文件或输入 IPA 下载直链。')
        ipa_info(path)
        return path.resolve()
    if not parsed.hostname:
        raise ValueError('请填写完整的 IPA 下载直链。')
    source = resolve_ipa_source(source, stage)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / 'input.ipa'
    partial = directory / 'input.ipa.part'
    stage('正在下载 IPA 安装包…')
    try:
        request = Request(source, headers={'User-Agent': 'LCWireless', 'Accept': 'application/octet-stream'})
        with urlopen(request, timeout=60) as response, partial.open('wb') as output:
            expected = int(response.headers.get('Content-Length', 0))
            received = 0
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                received += len(chunk)
            if expected and received != expected:
                raise ValueError('IPA 下载不完整，请重试。')
        ipa_info(partial)
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    stage(f'IPA 下载完成（{received / 1024 / 1024:.1f} MiB）。')
    return path
