import json

import pytest
from jwcrypto.jwk import JWK
from jwcrypto.jws import JWS

from bittensor_jws.models import WalletHotkey
from .const import WALLETS


SUPPORTED = {'Ed25519', 'ML-DSA-65'}


@pytest.mark.parametrize("p", WALLETS)
def test_jwcrypto_jwk_compact(p: str):
    k = WalletHotkey.open(p)
    if k.alg not in SUPPORTED:
        pytest.skip()
    jwk = JWK.from_json(json.dumps(k.jwk())) # type: ignore



@pytest.mark.parametrize("p", WALLETS)
def test_jwcrypto_verify(p: str):
    k = WalletHotkey.open(p)
    if k.alg not in SUPPORTED:
        pytest.skip()
    jwk = JWK.from_json(json.dumps(k.jwk())) # type: ignore
    jws = JWS.from_jose_token(k.sign_jwt({'aud': 'foo'}))
    jws.verify(jwk, alg=k.alg) # type: ignore
    assert jws.payload == b'{"aud": "foo"}' # type: ignore