

WALLETS: list[str] = [
    'tests/wallets/alice/hotkeys/ed25519',
    'tests/wallets/alice/hotkeys/sr25519',
    'tests/wallets/alice/hotkeys/mldsa65',
    #'tests/wallets/bittensor_jws/hotkeys/falcon512',
    #'tests/wallets/bittensor_jws/hotkeys/falcon1024',
]


HOTKEYS: list[tuple[str, str]] = [
    ('alice', 'ed25519'),
    ('alice', 'sr25519'),
    ('alice', 'mldsa65'),
    ('alice', 'falcon512'),
    ('alice', 'falcon1024'),
]