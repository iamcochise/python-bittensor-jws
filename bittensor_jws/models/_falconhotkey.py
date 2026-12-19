from typing import Literal

from ._hotkey import Hotkey


class FalconHotkey(
    Hotkey[
        Literal['falcon512'] | Literal['falcon1024']
    ]
):
    __kty__ = 'AKP'