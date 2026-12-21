import ast
from pathlib import Path
import unittest

from windows.version_info import resource
from version import APP_VERSION

ROOT = Path(__file__).resolve().parents[1]


class WindowsSigningTests(unittest.TestCase):
    def test_product_metadata(self):
        data = resource(APP_VERSION)
        ast.parse(data, mode='eval')
        self.assertIn(f"StringStruct('ProductVersion', '{APP_VERSION}')", data)
        self.assertIn("StringStruct('ProductName', 'PasswortGenerator')", data)
        self.assertIn("prodvers=(0, 27, 0, 0)", resource("0.27.0"))
        iss = (ROOT / 'windows/PasswortGenerator.iss').read_text(encoding='utf-8')
        self.assertIn('VersionInfoProductName=PasswortGenerator', iss)
        self.assertIn('VersionInfoProductTextVersion={#MyAppVersion}', iss)

    def test_invalid_version(self):
        for version in ('', '1.2', '1.2.3-beta', '1.2.65536', "1.2.3'"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                resource(version)

    def test_signing_order(self):
        for workflow in ('build-windows', 'unstable'):
            data = (ROOT / f'.github/workflows/{workflow}.yml').read_text(encoding='utf-8')
            markers = ['--version-file', 'kind: app', '& $iscc', 'kind: setup',
                       'Hash final Windows installer', 'Get-FileHash']
            position = 0
            for marker in markers:
                position = data.index(marker, position) + len(marker)
            self.assertEqual(data.count("vars.SIGNPATH_MODE == 'required' && secrets.SIGNPATH_API_TOKEN"), 2)
