"""The folders a table's script names, and which of a source's folders they pick.

Core reads them from the script (`ctx.games.script_reads_of`); this matches what it reads
against the folders a source really has. A name is a folder's name in any case, and a `*`
in it stands for text the script builds from something it cannot read, so `*.FlexDMD`
fits `Taxi.FlexDMD`. Core's own matching is not importable from an extension, so the few
lines of it that are needed are here.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Named:
    """What a table's script names, as core read it."""

    dmd: tuple[str, ...] = ()
    music: tuple[str, ...] = ()
    music_files: tuple[str, ...] = ()
    pup: tuple[str, ...] = ()
    old_music_path: bool = False

    def __bool__(self) -> bool:
        return bool(self.dmd or self.music or self.music_files or self.pup
                    or self.old_music_path)


@dataclass
class Picked:
    """Which of a list of folders a list of names picks.

    `clashes` holds, for a name with a wildcard that fits more than one folder, the folders
    it fits: any of them could be the one meant, so none is picked. `absent` holds the names
    that fit no folder.
    """

    found: list[str] = field(default_factory=list)
    clashes: list[list[str]] = field(default_factory=list)
    absent: list[str] = field(default_factory=list)


def named_of(read: Any) -> Named:
    """The folders in one entry of `script_reads_of`'s answer. Nothing named where the
    answer is not the shape core documents."""
    folders = read.get("folders") if isinstance(read, dict) else None
    if not isinstance(folders, dict):
        return Named()

    def listed(key: str) -> tuple[str, ...]:
        held = folders.get(key)
        return tuple(str(one) for one in held if str(one)) if isinstance(held, list | tuple) \
            else ()

    return Named(dmd=listed("dmd"), music=listed("music"), music_files=listed("music_files"),
                 pup=listed("pup"), old_music_path=folders.get("old_music_path") is True)


def fitting(name: str, folders: Iterable[str]) -> list[str]:
    """The folders a name fits, in any case."""
    parts = name.casefold().split("*")
    wanted = re.compile(".*".join(re.escape(part) for part in parts))
    return [one for one in folders if wanted.fullmatch(one.casefold())]


def pick(names: Iterable[str], folders: Iterable[str]) -> Picked:
    """Of `folders`, those `names` pick. A name with a wildcard picks one only where it fits
    exactly one folder. A name made of nothing but wildcards says nothing and is passed
    over."""
    held = list(folders)
    done = Picked()
    for name in dict.fromkeys(names):
        if not name.replace("*", "").strip():
            continue
        hits = fitting(name, held)
        if not hits:
            done.absent.append(name)
        elif "*" not in name or len(hits) == 1:
            done.found.extend(one for one in hits if one not in done.found)
        elif hits not in done.clashes:
            done.clashes.append(hits)
    return done
