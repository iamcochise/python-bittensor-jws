from typing import Self

import sr25519
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from ._ristrettopublickey import RistrettoPublicKey


class RistrettoPrivateKey(RistrettoPublicKey):

    @classmethod
    def from_seed_bytes(cls, data: bytes) -> Self:
        if len(data) != 32:
            raise ValueError('A 32-byte secret seed is required.')
        x, d = sr25519.pair_from_seed(data) # type: ignore
        return cls(d, x) # type: ignore

    @classmethod
    def generate(cls):
        k = Ed25519PrivateKey.generate()
        x, d = sr25519.pair_from_seed(k.private_bytes_raw()) # type: ignore
        return cls(d, x) # type: ignore

    def __init__(self, d: bytes, x: bytes):
        self.d = d
        super().__init__(x=x)

    def public_key(self) -> RistrettoPublicKey:
        return RistrettoPublicKey(x=self.x)

    def sign(self, message: bytes) -> bytes:
        return sr25519.sign((self.x, self.d), message) # type: ignore