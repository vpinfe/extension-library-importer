"""What the import's report asks the person to look at, worked out as each game is made.

The report's other groups need no record of their own: a game that failed, one imported and
one left alone are already told by the run's rows and `already_here`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from . import plan as plan_for
from .cabinet import Cabinet

NEED_ROM = "need_rom"
NOT_MATCHED = "not_matched"
NO_WHEEL = "no_wheel"
DMD_ALONE = "dmd_alone"
NOT_BROUGHT = "not_brought"
DMD_CLASH = "dmd_clash"
MUSIC_OLD = "music_old"
DMD_MISSING = "dmd_missing"
# How many of a game's refused files are named before the rest are counted.
NAMED = 3


def items_for(ctx: Any, row: Mapping[str, Any], match: Any, cabinet: Cabinet,
              source: str = "") -> list[dict]:
    """The groups a made game belongs to, as `{group, key, game_id, name, reason}` with the
    game file's `table_id` where the group links to its settings.

    A game that failed belongs to none. A further build of a machine belongs only to the
    files that were not imported, which are its own. A game filled in rather than made
    is asked about its ROM, virtual DMD and refused files only, since its match and wheel
    are the person's own.

    The folders a table's script names add three: a DMD name that fits more than one of the
    source's folders, a music path VPX stopped reading, and a DMD folder the source never
    had. The last is not asked of a game the library already held, whose gap was there
    before, nor of a name with a wildcard, which only stands for the folder it might fit.
    """
    if not row["game_id"] or row["error"]:
        return []
    one = {"key": row["key"], "game_id": row["game_id"], "name": row["name"], "reason": ""}
    found = []
    refused = list(row.get("refused") or [])
    if refused:
        shown = ", ".join(refused[:NAMED])
        found.append({**one, "group": NOT_BROUGHT, "reason": shown if len(refused) <= NAMED
                      else ctx.t("report.refused_more", names=shown, count=len(refused) - NAMED)})
    found.extend(_folders(ctx, row, one, source))
    if row.get("joined"):
        return found
    rom = str(row.get("rom") or "")
    if row["table"] and rom and not row.get("rom_there"):
        found.append({**one, "group": NEED_ROM, "reason": rom})
    if not row.get("existing"):
        if not row.get("matched"):
            reason = getattr(match, "reason", "")
            found.append({**one, "group": NOT_MATCHED,
                          "reason": ctx.t(f"why.{reason}") if reason in plan_for.WHY else ""})
        if not row.get("wheel"):
            found.append({**one, "group": NO_WHEEL})
    place = cabinet.dmd.get(rom.casefold()) if row["table"] and rom else None
    if place:
        found.append({**one, "group": DMD_ALONE, "table_id": row.get("table_id", ""),
                      "reason": ctx.t("report.dmd_place", left=place[0], top=place[1])})
    return found


def _spelled(ctx: Any, names: list[str]) -> str:
    """`a`, `a and b`, `a, b and c`."""
    return names[0] if len(names) == 1 else ctx.t(
        "report.and", names=", ".join(names[:-1]), last=names[-1])


def _folders(ctx: Any, row: Mapping[str, Any], one: dict, source: str) -> list[dict]:
    """The rows the folders a script names leave, from what the run noted on the game."""
    notes = row.get("folders") or {}
    found = []
    clashes = [list(each) for each in notes.get("clash") or []]
    if clashes:
        names = "; ".join(_spelled(ctx, each) for each in clashes)
        found.append({**one, "group": DMD_CLASH, "reason": ctx.t("report.dmd_clash", names=names)
                      if all(len(each) == 2 for each in clashes)
                      else ctx.t("report.dmd_clash_many", names=names)})
    if notes.get("old_music"):
        found.append({**one, "group": MUSIC_OLD, "reason": ctx.t("report.music_old")})
    absent = [name for name in notes.get("absent") or [] if "*" not in name]
    if absent and not row.get("existing"):
        found.append({**one, "group": DMD_MISSING, "reason": ctx.t(
            "report.dmd_missing", name=_spelled(ctx, absent),
            source=source or ctx.t("report.source_fallback"))})
    return found
