"""Sign and verify canonical release metadata with GitHub Actions OIDC and Sigstore."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ISSUER = 'https://token.actions.githubusercontent.com'
WORKFLOWS = 'https://github.com/TimBooH/Passwort-Generator/.github/workflows/'
MAX_BUNDLE = 256 * 1024


def identity(channel, name):
    if channel == 'unstable':
        return WORKFLOWS + 'unstable.yml@refs/heads/unstable'
    if channel != 'stable':
        raise ValueError('Unknown channel')
    workflow = 'build-windows' if name.endswith('.exe') else 'build-and-release'
    return WORKFLOWS + workflow + '.yml@refs/heads/main'


def manifest(channel, version, asset):
    return json.dumps(['PasswortGenerator-v1', channel, version, asset['name'],
                       asset['size'], asset['digest']], separators=(',', ':')).encode('ascii')


def verify_release(channel, version, asset, raw):
    if not raw or len(raw) > MAX_BUNDLE:
        raise ValueError('Missing or oversized signature')
    from sigstore.models import Bundle
    from sigstore.verify import Verifier
    from sigstore.verify.policy import Identity
    verifier = Verifier.production(offline=True)
    policy = Identity(identity=identity(channel, asset['name']), issuer=ISSUER)
    verifier.verify_artifact(manifest(channel, version, asset), Bundle.from_json(raw), policy)


def sign(channel, version, filename):
    path = Path(filename)
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    asset = dict(name=path.name, size=path.stat().st_size, digest='sha256:' + digest)
    bundle = Path(filename + '.sigstore.json')
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'manifest.json'
        source.write_bytes(manifest(channel, version, asset))
        subprocess.run([sys.executable, '-m', 'sigstore', 'sign', '--bundle', str(bundle),
                        str(source)], check=True)
    verify_release(channel, version, asset, bundle.read_bytes())
    # Also exercise rejection with the genuine production signature.
    from sigstore.errors import VerificationError
    try:
        verify_release(channel, version + '-wrong', asset, bundle.read_bytes())
    except VerificationError:
        return
    raise RuntimeError('Signature accepted a different version')


if __name__ == '__main__':
    for package in sys.argv[3:]:
        sign(sys.argv[1], sys.argv[2], package)
