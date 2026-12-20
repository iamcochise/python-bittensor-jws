import datetime
from typing import Any

from .models import WalletHotkey
from .types import JWSEncoder
from .types import RistrettoPrivateKey
from .types import RistrettoPublicKey


__all__: list[str] = [
    'RistrettoPrivateKey',
    'RistrettoPublicKey',
    'WalletHotkey',
    'create_assertion',
    'hotkey',
    'jwk_ss58_address',
    'sign_claims',
    'unpack_token',
]

def hotkey(ck: str, hk: str, wallet_dir: str | None = None):
    """Load the given hotkey and return a :class:`WalletHotkey`
    object.
    """
    return WalletHotkey.load(ck, hk, wallet_dir=wallet_dir)


def create_assertion(
    ck: str,
    hk: str,
    aud: str,
    *,
    now: datetime.datetime | None = None,
    ttl: int = 300,
    wallet_dir: str | None = None,
    jti: str | None = None
) -> str:
    """Create a JSON Web Token (JWT) holding an identity assertion
    about the specified hotkey. Return a string holding the JWT.

    An example of a JWT claims set is provided below:

    .. code-block:: json

        {
            "jti": "XGng6u-YcFY2u4L3qIDcrlJvri4VC2THT5fha4w8jPw",
            "aud": "https://bittensor.org",
            "iss": "5F9Vy1T5S7k9JBBmD7eAyZMQ2eJFrhnMiogXvJzcAEryoV4o",
            "sub": "5F9Vy1T5S7k9JBBmD7eAyZMQ2eJFrhnMiogXvJzcAEryoV4o",
            "iat": 1797695729,
            "nbf": 1797695729,
            "exp": 1797696029
        }

    The protected header parameters of the JSON Web Signature (JWS)
    contains the public key of the Bittensor hotkey:

    .. code-block:: json

        {
            "alg": "Sr25519",
            "kid": "5F9Vy1T5S7k9JBBmD7eAyZMQ2eJFrhnMiogXvJzcAEryoV4o",
            "jwk": {
                "kty": "OKP",
                "crv": "Sr25519",
                "x": "iFzmVWa8soWRYDtL2GP9KT6dWTGfzDwdZDuTePkyMmc"
            }
        }

    Note that ``Sr25519`` is a non-standard algorithm. For interoptability
    with common JOSE libraries, either ``Ed25519`` or ``ML-DSA-65``
    must be used. Refer to the Bittensor documentation on how to
    generate keys of these types. If the consuming application of the
    JWT must support ``Sr25519``, this may be implemented using the
    :class:`RistrettoPrivateKey` and :class:`RistrettoPublicKey`
    classes.

    The `ck` parameter specifies the coldkey and the `hk` parameter
    specifies the hotkey.

    The `aud` parameter sets the audience where the token is intended
    to be used. It corresponds to the ``aud`` claim in the JWT.

    The ``iat`` and ``nbf`` JWT claims are inferred from the current
    date and time. If a different date and time is required, provide
    a :class:`datetime.datetime` instance with the `now` parameter.

    The ``exp`` claim in the JWT is calculated from the current date
    and time or the `now` argument. It may be specified using the `ttl`
    parameter, which is an integer representing the time-to-live for the
    JWT in seconds. It defaults to ``300`` seconds (5 minutes).

    To protect against replay attacks, a JWT assertion normally contains
    a ``jti`` claim, which is a unique value. It defaults to a base64
    urlencoded pseudorandom value, or may be specified using the `jti`
    parameter.

    If the Bittensor wallets are in a non-standard directory, use
    the `wallet_dir` parameter to specify it.
    """
    k = hotkey(ck, hk, wallet_dir=wallet_dir)
    return k.assertion(
        aud=aud,
        now=now,
        ttl=ttl,
        jti=jti
    )


def jwk_ss58_address(jwk: dict[str, Any]) -> str:
    """Calculate the SS58 from the given JSON Web Key (JWK)."""
    return JWSEncoder.jwk_to_ss58(jwk)


def sign_claims(
    ck: str,
    hk: str,
    claims: dict[str, Any],
    *,
    wallet_dir: str | None = None,
    typ: str | None = None
):
    """Signs `claims` as JWT claims using the hotkey
    identified by `ck` and `hk`.

    The optional `typ` parameter may be used to specify the ``typ``
    header parameter for the resulting JSON Web Signature (JWS).
    """
    k = WalletHotkey.load(ck, hk, wallet_dir=wallet_dir)
    return k.sign_jwt(claims, typ=typ)


def unpack_token(t: str) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
    """Unpacks a JSON Web Token (JWT) into a tuple of
    protected header parameters, the public key, and the
    JWT claims set.

    THe `t` parameter is a compact-encoded JWS. JWS general
    or flattened serialization is not supported.

    .. warning::

        The :func:`unpack_token()` function does not validate the
        signature of the JWT.
    """
    protected, claims = JWSEncoder.inspect_token(t)
    return protected, protected.pop('jwk', None), claims