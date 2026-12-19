import hashlib
import hmac
from typing import Any
from typing import Literal

from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey

from ._hotkey import Hotkey


class MLDSAHotkey(
    Hotkey[
        Literal['mldsa65'],
        MLDSA65PrivateKey,
        MLDSA65PublicKey
    ]
):
    __kty__ = 'AKP'

    def private_key(self, profile: int = 5, index: int = 0) -> MLDSA65PrivateKey:
        prk = hmac.new(b'bittensor/ms/v2/derive', self.seed, hashlib.sha512).digest()
        info = bytes([2, profile, 0]) + index.to_bytes(8, 'little')
        key_seed = hmac.new(prk, info + b'\x01', hashlib.sha512).digest()[:32]
        return MLDSA65PrivateKey.from_seed_bytes(key_seed)

    def public_address(self, profile: int = 5, index: int = 0) -> str:
        pk_raw = self.private_key(profile=profile, index=index).public_key().public_bytes_raw()
        commit = hashlib.shake_256(b'bittensor/ms/v2/key' + bytes([2, 4]) + pk_raw).digest(64)
        account_id = hashlib.blake2b(
            b'bittensor/ms/v2/account' + bytes([2, profile]) + commit,
            digest_size=32,
        ).digest()
        return self.ss58_encode(account_id, ss58_format=42)

    def jwk(self) -> dict[str, Any]:
        return {
            'kty': self.__kty__,
            'alg': 'ML-DSA-65',
            'pub': self.b64encode(
                self.private_key().public_key().public_bytes_raw()
            ).decode('ascii'),
        }

    def sign(self, m: bytes) -> bytes:
        assert isinstance(m, bytes), m
        return self.private_key().sign(m, b'')