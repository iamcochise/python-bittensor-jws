import base64
import hashlib
import json
from typing import Any


class JWSEncoder:

    @staticmethod
    def ss58_encode(account_id: bytes, ss58_format: int = 42) -> str:
        if len(account_id) != 32: # pragma: no cover
            raise ValueError('account_id must be 32 bytes')
        if not (0 <= ss58_format < 64): # pragma: no cover
            raise ValueError('Prefix length must be 1')

        payload = bytes([ss58_format]) + account_id
        checksum = hashlib.blake2b(b'SS58PRE' + payload, digest_size=64).digest()[:2]
        data = payload + checksum

        alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
        num = int.from_bytes(data, 'big')
        chars: list[str] = []
        while num:
            num, rem = divmod(num, 58)
            chars.append(alphabet[rem])
        for b in data:
            if b == 0: # pragma: no cover
                chars.append('1')
            else:
                break
        return ''.join(reversed(chars))

    @staticmethod
    def b64encode(v: bytes):
        return base64.urlsafe_b64encode(v).rstrip(b'=')

    @staticmethod
    def b64decode(data: str) -> bytes:
        return base64.urlsafe_b64decode(data + '=' * (-len(data) % 4))

    @staticmethod
    def encode_claims(claims: dict[str, Any]):
        return JWSEncoder.b64encode(json.dumps(claims).encode('utf-8'))

    @staticmethod
    def encode_header(protected: dict[str, Any]):
        return JWSEncoder.b64encode(json.dumps(protected).encode('utf-8'))

    @staticmethod
    def jwk_to_ss58(
        jwk: dict[str, Any],
        mldsa_profile: int = 5
    ) -> str:
        kty = jwk.get('kty')

        if kty == 'OKP' and jwk.get('crv') in ('Ed25519', 'Sr25519'):
            account_id = JWSEncoder.b64decode(jwk['x'])
            return JWSEncoder.ss58_encode(account_id)

        if kty == 'AKP' and jwk.get('alg') == 'ML-DSA-65':
            pk_raw = JWSEncoder.b64decode(jwk['pub'])
            commit = hashlib.shake_256(b'bittensor/ms/v2/key' + bytes([2, 4]) + pk_raw).digest(64)
            account_id = hashlib.blake2b(
                b'bittensor/ms/v2/account' + bytes([2, mldsa_profile]) + commit,
                digest_size=32,
            ).digest()
            return JWSEncoder.ss58_encode(account_id)

        raise ValueError(f'Unsupported JWK: {jwk}') # pragma: no cover

    @staticmethod
    def inspect_token(t: str) -> tuple[dict[str, Any], dict[str, Any]]:
        protected, claims, _ = str.split(t, '.')
        return (
            json.loads(JWSEncoder.b64decode(protected)),
            json.loads(JWSEncoder.b64decode(claims)),
        )