from typing import Any
from typing import Literal

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from ._hotkey import Hotkey


class Ed25519Hotkey(
    Hotkey[
        Literal['ed25519'],
        Ed25519PrivateKey,
        Ed25519PublicKey
    ]
):
    __kty__ = 'OKP'

    def private_key(self) -> Ed25519PrivateKey:
        return Ed25519PrivateKey.from_private_bytes(self.seed)

    def public_address(self) -> str:
        return self.ss58_encode(self.public_key().public_bytes_raw())

    def jwk(self) -> dict[str, Any]:
        return {
            'kty': self.__kty__,
            'crv': 'Ed25519',
            'x': self.b64encode(self.public_key().public_bytes_raw()).decode('ascii'),
        }

    def sign(self, m: bytes):
        return self.private_key().sign(m)