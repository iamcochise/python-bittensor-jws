import sr25519
from cryptography.exceptions import InvalidSignature


class RistrettoPublicKey:
    InvalidSignature = InvalidSignature

    def __init__(self, x: bytes):
        self.x = x

    def public_bytes_raw(self):
        return self.x

    def verify(self, signature: bytes, data: bytes):
        try:
            if not sr25519.verify(signature, data, self.x): # type: ignore
                raise self.InvalidSignature
        except ValueError:
            raise self.InvalidSignature