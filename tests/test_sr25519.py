import os
import pytest

from bittensor_jws.types import RistrettoPrivateKey
from bittensor_jws.types import RistrettoPublicKey


def test_sign_and_verify():
    m = b'Hello world'
    k = RistrettoPrivateKey.generate()
    p = k.public_key()
    s = k.sign(m)
    p.verify(s, m)
    with pytest.raises(RistrettoPublicKey.InvalidSignature):
        p.verify(b'', m)
    with pytest.raises(RistrettoPublicKey.InvalidSignature):
        p.verify(s, b'')


def test_seed_length_enforcement():
    RistrettoPrivateKey.from_seed_bytes(os.urandom(32))
    with pytest.raises(ValueError):
        RistrettoPrivateKey.from_seed_bytes(os.urandom(31))
    with pytest.raises(ValueError):
        RistrettoPrivateKey.from_seed_bytes(os.urandom(33))