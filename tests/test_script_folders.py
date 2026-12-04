"""Protects: (a) a folder the script names is brought, or left, as the script spells it."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from common.extensions import host

host.Registry().load(host.BUNDLED_DIR / "library_importer")

from vpinfe_ext_library_importer import beside, script_folders  # noqa: E402


class NamedOfTests(unittest.TestCase):
    def test_what_core_read_is_what_the_script_names(self) -> None:
        named = script_folders.named_of({"folders": {
            "dmd": ["A.FlexDMD"], "music": ["Mix"], "music_files": ["t.ogg"], "pup": ["pack"],
            "old_music_path": True}})

        self.assertEqual((named.dmd, named.music, named.music_files, named.pup,
                          named.old_music_path),
                         (("A.FlexDMD",), ("Mix",), ("t.ogg",), ("pack",), True))
        self.assertTrue(named)

    def test_an_answer_that_is_not_the_documented_shape_names_nothing(self) -> None:
        for answer in (None, "x", {}, {"folders": None}, {"folders": {"dmd": "A"}}):
            self.assertFalse(script_folders.named_of(answer), answer)


class PickTests(unittest.TestCase):
    FOLDERS = ["Taxi.FlexDMD", "Other.FlexDMD", "MFDOOMDMD"]

    def test_a_name_is_a_folder_in_any_case(self) -> None:
        self.assertEqual(script_folders.pick(["mfdoomdmd"], self.FOLDERS).found, ["MFDOOMDMD"])

    def test_a_wildcard_picks_only_where_it_fits_one_folder(self) -> None:
        one = script_folders.pick(["Ta*.FlexDMD"], self.FOLDERS)
        two = script_folders.pick(["*.FlexDMD"], self.FOLDERS)

        self.assertEqual((one.found, one.clashes), (["Taxi.FlexDMD"], []))
        self.assertEqual((two.found, two.clashes), ([], [["Taxi.FlexDMD", "Other.FlexDMD"]]))

    def test_a_name_that_fits_nothing_is_absent(self) -> None:
        self.assertEqual(script_folders.pick(["Gone"], self.FOLDERS).absent, ["Gone"])

    def test_a_name_of_nothing_but_wildcards_says_nothing(self) -> None:
        done = script_folders.pick(["*", "**"], self.FOLDERS)

        self.assertEqual((done.found, done.clashes, done.absent), ([], [], []))

    def test_a_repeated_name_is_one_pick(self) -> None:
        self.assertEqual(script_folders.pick(["a", "A"], ["A"]).found, ["A"])


class DmdNamedTests(unittest.TestCase):
    def test_the_folders_beside_the_table_are_the_ones_picked_from(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Taxi.vpx").write_bytes(b"t")
            (root / "MFDOOMDMD").mkdir()
            (root / "Else").mkdir()
            here = beside.Beside()

            chosen, picked = here.dmd_named(
                str(root / "Taxi.vpx"), script_folders.Named(dmd=("MFDOOMDMD", "Gone")))

            self.assertEqual(([one.name for one in chosen], picked.absent),
                             (["MFDOOMDMD"], ["Gone"]))

    def test_no_names_or_no_file_picks_nothing(self) -> None:
        here = beside.Beside()

        self.assertEqual(here.dmd_named("", script_folders.Named(dmd=("A",)))[0], [])
        self.assertEqual(here.dmd_named("x/T.vpx", None)[0], [])
        self.assertEqual(here.dmd_named("x/T.vpx", script_folders.Named())[0], [])


if __name__ == "__main__":
    unittest.main()
