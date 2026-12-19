from typing import Any
from typing import Generic
from typing import TypeVar

import pydantic_core
import pydantic

from bittensor_jws.types import JWSEncoder


T = TypeVar('T')
K = TypeVar('K', default=bytes)
P = TypeVar('P', default=bytes)


class Hotkey(pydantic.BaseModel, Generic[T, K, P], JWSEncoder):
    __kty__: str

    scheme: T = pydantic.Field(
        default=...,
        alias='signingScheme'
    )

    seed: bytes = pydantic.Field(
        default=...,
        alias='secretSeed'
    )

    p: bytes = pydantic.Field(
        default=...,
        alias='publicKey'
    )

    ss58_address: str = pydantic.Field(
        default=...,
        alias='ss58Address'
    )

    @pydantic.field_validator('p', 'seed', mode='before')
    def _validate_seed(cls, v: str | bytes):
        if isinstance(v, str):
            if not str.startswith(v, '0x'):
                raise pydantic_core.PydanticCustomError(
                    'bittensor_encoding_error',
                    "The secretSeed input value must be hex-encoded."
                )
            v = bytes.fromhex(v[2:])
        return v

    @pydantic.field_serializer('seed', mode='plain', when_used='always')
    def _serialize_seed(self, v: bytes):
        return '0x' + v.hex()

    def jwk(self) -> dict[str, Any]:
        raise NotImplementedError

    def private_key(self) -> K:
        raise NotImplementedError

    def public_address(self) -> str:
        raise NotImplementedError

    def public_key(self) -> P:
        return self.private_key().public_key() # type: ignore

    def sign(self, m: bytes) -> bytes:
        raise NotImplementedError