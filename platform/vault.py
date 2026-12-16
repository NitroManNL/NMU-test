"""Afzonderlijke sleutels voor accountgegevens en SQLite-archieven."""
import base64
import hashlib
import os
from pathlib import Path
import secrets
import stat

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def create_key(path):
    path = Path(path)
    data = secrets.token_bytes(32)
    with open(
            path, 'xb', opener=lambda p, flags: os.open(p, flags, 0o600)) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    return data


def read_key(path):
    path = Path(path)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size != 32:
        raise ValueError('Gebruik een NMU-sleutelbestand van 32 bytes.')
    if os.name == 'posix' and info.st_mode & 0o077:
        raise ValueError('Beperk de toegang tot het sleutelbestand tot de eigenaar.')
    return path.read_bytes()


def account_key(folder, pg, *, initialize=False):
    keyfile = os.getenv('NMU_ACCOUNT_KEY_FILE')
    if keyfile:
        return read_key(keyfile)
    if pg:
        if os.getenv('NMU_STAGE_KEY'):
            key=bytes.fromhex(os.environ['NMU_STAGE_KEY'])
            if len(key)==32:return key
        raise ValueError('Configureer NMU_ACCOUNT_KEY_FILE voor PostgreSQL.')
    path = Path(folder)/'accounts.key'
    if initialize and not path.exists():
        return create_key(path)
    return read_key(path)


def key_id(key):
    return hashlib.sha256(key).hexdigest()


def seal(key, context, value):
    nonce = secrets.token_bytes(12)
    protected = AESGCM(key).encrypt(nonce, value.encode(), context.encode())
    return 'v1.' + base64.urlsafe_b64encode(nonce + protected).decode()


def unseal(key, context, value):
    if not value.startswith('v1.'):
        raise ValueError('Onbekende versleuteling.')
    blob = base64.urlsafe_b64decode(value[3:])
    return AESGCM(key).decrypt(blob[:12], blob[12:], context.encode()).decode()
