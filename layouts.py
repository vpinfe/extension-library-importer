"""How PinballX, PinballY and Popper lay their media out, which core reads.

Core holds the folder tables and the rule that files a name under a game, so this
importer and core's Media Folders page agree. `use` is called once, when the importer
loads, with core's `ctx.media_layouts`; every reader here asks it.
"""

from __future__ import annotations

from typing import Any

from . import mapping

_door: Any = None


def use(door: Any) -> None:
    """Take core's layout reader, and fill the kind tables `mapping` looks folders up in.

    The tables are filled in place, so a module that already holds one sees the answer.
    """
    global _door
    _door = door
    mapping.PINBALLX_KINDS.clear()
    mapping.PINBALLX_KINDS.update(door.kinds("pinballx"))
    mapping.POPPER_KINDS.clear()
    mapping.POPPER_KINDS.update(door.kinds("popper"))
    mapping.FLYER_PAGES[:] = door.flyer_pages()


def door() -> Any:
    if _door is None:
        raise RuntimeError("the importer has not been given core's media layouts")
    return _door
