"""Generate PyInstaller's Windows version resource from the app's one version."""
from pathlib import Path
import re


def resource(version):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
        raise ValueError('Invalid app version')
    parts = tuple(map(int, version.split('.'))) + (0,)
    if max(parts) > 65535:
        raise ValueError('Invalid Windows version component')
    return f"""VSVersionInfo(
    ffi=FixedFileInfo(filevers={parts}, prodvers={parts}, mask=63, flags=0,
                      OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
    kids=[StringFileInfo([StringTable('040904B0', [
        StringStruct('FileDescription', 'PasswortGenerator'),
        StringStruct('FileVersion', '{version}'),
        StringStruct('InternalName', 'PasswortGenerator'),
        StringStruct('OriginalFilename', 'PasswortGenerator.exe'),
        StringStruct('ProductName', 'PasswortGenerator'),
        StringStruct('ProductVersion', '{version}')
    ])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])
"""


if __name__ == '__main__':
    from version import APP_VERSION
    Path('windows-version.txt').write_text(resource(APP_VERSION), encoding='utf-8')
