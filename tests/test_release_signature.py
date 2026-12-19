import unittest
from release_signature import MAX_BUNDLE, identity, manifest, verify_release


class ReleaseSignatureTests(unittest.TestCase):
    def test_metadata_binding(self):
        asset = dict(name='a.exe', size=100, digest='sha256:' + '1' * 64)
        original = manifest('stable', 'v1', asset)
        for key, value in (('name', 'b.exe'), ('size', 1), ('digest', 'different')):
            self.assertNotEqual(original, manifest('stable', 'v1', {**asset, key: value}))
        self.assertNotEqual(original, manifest('unstable', 'v1', asset))
        self.assertNotEqual(original, manifest('stable', 'v2', asset))

    def test_trust_boundaries(self):
        self.assertTrue(identity('unstable', 'x.exe').endswith('unstable.yml@refs/heads/unstable'))
        self.assertTrue(identity('stable', 'x.exe').endswith('build-windows.yml@refs/heads/main'))
        self.assertTrue(identity('stable', 'x.AppImage').endswith('build-and-release.yml@refs/heads/main'))
        with self.assertRaises(ValueError):
            identity('other', 'x.exe')
        for raw in (b'', bytes(MAX_BUNDLE + 1)):
            with self.assertRaises(ValueError):
                verify_release('stable', 'v1', {}, raw)
