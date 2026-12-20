import datetime

import pytest

from bittensor_jws.models import WalletHotkey
from .const import WALLETS


@pytest.mark.parametrize("p,kty", zip(WALLETS, ['OKP', 'OKP', 'AKP', 'AKP', 'AKP']))
def test_kty(p: str, kty: str):
    k = WalletHotkey.open(p)
    assert k.kty == kty


@pytest.mark.parametrize("p", WALLETS)
def test_create_assertion(p: str):
    aud = 'https://bittensor.org'
    k = WalletHotkey.open(p)
    t = k.assertion(aud)
    header, claims = WalletHotkey.inspect_token(t)
    assert isinstance(header, dict)
    assert isinstance(claims, dict)
    assert claims.get('aud') == aud


@pytest.mark.parametrize("p", WALLETS)
def test_now_argument_is_respected(p: str):
    aud = 'https://bittensor.org'
    now = datetime.datetime.now(datetime.timezone.utc)
    k = WalletHotkey.open(p)
    t = k.assertion(aud, now=now)
    header, claims = WalletHotkey.inspect_token(t)
    assert isinstance(header, dict)
    assert isinstance(claims, dict)
    assert claims.get('iat') == int(now.timestamp())
    assert claims.get('nbf') == int(now.timestamp())


@pytest.mark.parametrize("p", WALLETS)
def test_exp_is_calculated_from_now(p: str):
    aud = 'https://bittensor.org'
    ttl = 30
    now = datetime.datetime.now(datetime.timezone.utc)
    k = WalletHotkey.open(p)
    t = k.assertion(aud, now=now, ttl=30)
    header, claims = WalletHotkey.inspect_token(t)
    assert isinstance(header, dict)
    assert isinstance(claims, dict)
    assert claims.get('exp') == int(now.timestamp()) + ttl


@pytest.mark.parametrize("p", WALLETS)
def test_typ_defaults_to_none(p: str):
    aud = 'https://bittensor.org'
    k = WalletHotkey.open(p)
    t = k.sign_jwt({'aud': aud})
    header, claims = WalletHotkey.inspect_token(t)
    assert isinstance(header, dict)
    assert isinstance(claims, dict)
    assert claims.get('aud') == aud
    assert 'typ' not in header


@pytest.mark.parametrize("p", WALLETS)
def test_typ_is_added_to_header(p: str):
    aud = 'https://bittensor.org'
    k = WalletHotkey.open(p)
    t = k.sign_jwt({'aud': aud}, typ='bittensor-assertion+jwt')
    header, claims = WalletHotkey.inspect_token(t)
    assert isinstance(header, dict)
    assert isinstance(claims, dict)
    assert claims.get('aud') == aud
    assert header.get('typ') == 'bittensor-assertion+jwt'


@pytest.mark.parametrize("p", WALLETS)
def test_oauth_request(p: str):
    k = WalletHotkey.open(p)
    params = k.request(
        'https://bittensor.org',
        scope={"foo"},
        target_resource='https://bittensor.org'
    )
    assert params.get('requested_token_type') == 'urn:ietf:params:oauth:token-type:access_token'
    assert params.get('grant_type') == 'urn:ietf:params:oauth:grant-type:token-exchange'
    assert params.get('subject_token_type') == 'urn:ietf:params:oauth:token-type:jwt'


@pytest.mark.parametrize("p", WALLETS)
def test_oauth_request_with_actor_token(p: str):
    k = WalletHotkey.open(p)
    params = k.request(
        'https://bittensor.org',
        scope={"foo"},
        target_resource='https://bittensor.org',
        actor_token='foo',
        actor_token_type='urn:ietf:params:oauth:token-type:jwt'
    )
    assert params.get('actor_token') == 'foo'
    assert params.get('actor_token_type') == 'urn:ietf:params:oauth:token-type:jwt'


@pytest.mark.parametrize("p", WALLETS)
def test_oauth_request_with_actor_token_requires_actor_token_type(p: str):
    k = WalletHotkey.open(p)
    with pytest.raises(ValueError):
        k.request(
            'https://bittensor.org',
            scope={"foo"},
            target_resource='https://bittensor.org',
            actor_token='foo',
        )