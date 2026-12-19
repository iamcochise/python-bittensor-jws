from typing import Any
from typing import Literal

from bittensor_jws.types import RistrettoPrivateKey
from bittensor_jws.types import RistrettoPublicKey
from ._hotkey import Hotkey


class Sr25519Hotkey(
    Hotkey[
        Literal['sr25519'],
        RistrettoPrivateKey,
        RistrettoPublicKey
    ]
):
    __kty__ = 'OKP'

    def private_key(self) -> RistrettoPrivateKey:
        return RistrettoPrivateKey.from_seed_bytes(self.seed)

    def public_address(self) -> str:
        return self.ss58_encode(bytes(self.public_key().public_bytes_raw()))

    def sign(self, m: bytes) -> bytes:
        return self.private_key().sign(m)

    def jwk(self) -> dict[str, Any]:
        return {
            'kty': self.__kty__,
            'crv': 'Sr25519',
            'x': self.b64encode(bytes(self.public_key().public_bytes_raw())).decode('ascii'),
        }