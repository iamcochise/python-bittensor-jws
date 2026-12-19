import pydantic
import pytest

from bittensor_jws.models import WalletHotkey
from .const import WALLETS
from .const import HOTKEYS


@pytest.mark.parametrize("p", WALLETS)
def test_load(p: str):
    WalletHotkey.open(p)


@pytest.mark.parametrize("p", WALLETS)
def test_ss58_address_from_jwk(p: str):
    k = WalletHotkey.open(p)
    assert k.ss58_address == k.jwk_to_ss58(k.jwk())


@pytest.mark.parametrize("p", WALLETS)
def test_ss58_calculation(p: str):
    k = WalletHotkey.open(p)
    assert k.ss58_address == k.public_address()


@pytest.mark.parametrize("p", WALLETS)
def test_seed_must_prefix_0x(p: str):
    k = WalletHotkey.open(p)
    d = k.model_dump(by_alias=True)
    d['secretSeed'] = d['secretSeed'].lstrip('0x')
    with pytest.raises(pydantic.ValidationError):
        WalletHotkey.model_validate(d)


@pytest.mark.parametrize("p", WALLETS)
def test_seed_is_retained(p: str):
    k1 = WalletHotkey.open(p)
    k2 = WalletHotkey.model_validate(k1.model_dump(by_alias=True))
    assert k1.seed == k2.seed


@pytest.mark.parametrize("coldkey,hotkey", HOTKEYS)
def test_load_by_name(coldkey: str, hotkey: str):
    WalletHotkey.load(coldkey, hotkey, wallet_dir='tests/wallets')