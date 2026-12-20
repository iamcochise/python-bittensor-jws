import datetime
import os
import pathlib
import secrets
from typing import Annotated
from typing import Any
from typing import ClassVar

import pydantic

from bittensor_jws.types import JWSEncoder
from ._ed25519hotkey import Ed25519Hotkey
from ._falconhotkey import FalconHotkey
from ._mldsahotkey import MLDSAHotkey
from ._sr25519hotkey import Sr25519Hotkey


class WalletHotkey(JWSEncoder, pydantic.RootModel[
    Annotated[
        Sr25519Hotkey |
        Ed25519Hotkey |
        MLDSAHotkey |
        FalconHotkey,
        pydantic.Field(discriminator='scheme')
    ]
]):
    WALLET_DIR: ClassVar[pathlib.Path] = pathlib.Path('~/.bittensor/wallets')

    @staticmethod
    def _wallet_path(v: pathlib.Path | str | None):
        return pathlib.Path(v or os.getenv('BT_WALLET_PATH') or WalletHotkey.WALLET_DIR)

    @property
    def alg(self):
        """The algorithm of the hotkey as specified in RFC 7518 and JOSE
        IETF drafts.
        """
        match self.root.scheme:
            case 'ed25519'    : return 'Ed25519'
            case 'falcon1024' : return 'FN-DSA-1024'
            case 'falcon512'  : return 'FN-DSA-512'
            case 'mldsa65'    : return 'ML-DSA-65'
            case 'sr25519'    : return 'Sr25519'

    @property
    def kty(self):
        """The ``kty`` parameter as used with a JSON Web Key (JWK)."""
        return self.root.__kty__

    @property
    def seed(self):
        return self.root.seed

    @property
    def ss58_address(self):
        return self.root.ss58_address

    @classmethod
    def open(cls, p: pathlib.Path | str):
        """Loads the hotkey from the given path."""
        with open(pathlib.Path(p).expanduser(), 'r') as f:
            return cls.model_validate_json(f.read(), by_alias=True)

    @classmethod
    def load(
        cls,
        coldkey: str,
        hotkey: str,
        wallet_dir: pathlib.Path | str | None = None
    ):
        wallet_dir = cls._wallet_path(wallet_dir)
        return cls.open(wallet_dir.joinpath(coldkey).joinpath('hotkeys').joinpath(hotkey))

    def assertion(
        self,
        aud: str,
        now: datetime.datetime | None = None,
        ttl: int = 300,
        jti: str | None = None,
        typ: str | None = None
    ) -> str:
        """Create a JWT identity assertion about this hotkey."""
        now = now or datetime.datetime.now(datetime.timezone.utc)
        return self.sign_jwt(
            {
                'jti': jti or secrets.token_urlsafe(32),
                'aud': aud,
                'iss': self.ss58_address,
                'sub': self.ss58_address,
                'iat': int(now.timestamp()),
                'nbf': int(now.timestamp()),
                'exp': int((now + datetime.timedelta(seconds=ttl)).timestamp())
            },
            typ=typ
        )

    def jwk(self):
        """Represent the hotkey as a JSON Web Key (JWK)"""
        return self.root.jwk()

    def private_key(self):
        return self.root.private_key()

    def public_address(self):
        """Calculate the public address of the hotkey."""
        return self.root.public_address()

    def public_key(self):
        return self.root.public_key()

    def request(
        self,
        token_endpoint: str,
        *,
        scope: set[str],
        target_resource: str,
        token_type: str = 'urn:ietf:params:oauth:token-type:access_token',
        actor_token: str | None = None,
        actor_token_type: str | None = None
    ) -> dict[str, Any]:
        """Create the parameters for an OAuth 2.x token exchange request.

        The `token_endpoint' argument is the URI of the authorization servers'
        token endpoint.

        The `target_resource` parameter specifies the resource where the
        access token is intended to be used.

        By default, the token exchange requests a generic OAuth 2.x
        access token. This may be further specified using the `token_type`
        argument.
        """
        params: dict[str, Any] = {
            'grant_type': 'urn:ietf:params:oauth:grant-type:token-exchange',
            'subject_token_type': 'urn:ietf:params:oauth:token-type:jwt',
            'subject_token': self.assertion(token_endpoint),
            'requested_token_type': token_type,
        }
        if scope:
            params['scope'] = ' '.join(sorted(map(str.strip, scope)))
        if target_resource:
            params['resource'] = target_resource
        if actor_token is not None:
            if actor_token_type is None:
                raise ValueError(
                    'The `actor_token_type` parameter can not be None if '
                    '`actor_token` is provided.'
                )
            params.update({
                'actor_token': actor_token,
                'actor_token_type': actor_token_type
            })
        return params

    def sign_jwt(
        self,
        claims: dict[str, Any],
        typ: str | None = None
    ) -> str:
        """Create a JSON Web Token (JWT) and sign the given `claims` using this
        key.
        """
        header: dict[str, Any] = {
            'alg': self.alg,
            'kid': self.root.ss58_address,
            'jwk': self.root.jwk()
        }
        if typ is not None:
            header['typ'] = typ
        m = b'.'.join([
            self.encode_header(header),
            self.encode_claims(claims)
        ])
        signature = self.sign(m)
        return b'.'.join([m, self.b64encode(signature)]).decode('ascii')

    def sign(self, m: bytes) -> bytes:
        """Signs the message `m` using the private key from the secret seed."""
        return self.root.sign(m)