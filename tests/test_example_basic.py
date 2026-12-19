import os
import pathlib


os.environ.setdefault(
    'BT_WALLET_PATH',
    str(pathlib.Path(__file__).parent.joinpath('wallets'))
)


def test_example():
    # [start: example1]
    from bittensor_jws import sign_claims

    t = sign_claims('alice', 'ed25519', claims={'message': 'Hello world!'})
    print(t)
    # [end: example1]

    # [start: example2]
    from bittensor_jws import unpack_token

    header, jwk, claims = unpack_token(t)
    # [end: example2]
    assert jwk is not None

    # [start: example3]
    from bittensor_jws import jwk_ss58_address

    print(jwk_ss58_address(jwk))
    # [end: example3]


    # [start: example4]
    from bittensor_jws import create_assertion

    # A self-asserted identity always needs an audience, which specifies
    # where the token is intended to be used.
    t = create_assertion('alice', 'ed25519', aud='https://bittensor.org')
    print(t)
    # [end: example4]