"""Remove selected plays must not empty one of the game's play groups (PBAI.AIGR): every shipped playbook has a play in every group, and a tester who removed all the dime plays of a playbook
got Ask Coach with the players standing in the huddle (PS3 and Xenia)."""
import csv
import unittest
from pathlib import Path

import guiHC09
import hc09_playgroups as PG

REPO = Path(__file__).resolve().parents[1]


def pbai(*rows):
    """rows: (BOKL, PLYL, AIGR)"""
    return [{"BOKL": b, "PBPL": p, "SETL": "0", "AIGR": g, "prct": "5"} for b, p, g in rows]


class PureTests(unittest.TestCase):
    def setUp(self):
        # play 1 and 2 are base plays (group 0 and 1), plays 3 and 4 are dime plays: 3 is in groups 1 and 7, 4 in group 7 only
        self.index = PG.index_rows(pbai(("9", "1", "0"), ("9", "2", "1"), ("9", "3", "1"), ("9", "3", "7"), ("9", "4", "7")))

    def test_index_unions_the_rows_of_a_play_and_skips_rows_without_ids(self):
        index = PG.index_rows(pbai(("9", "1", "0"), ("9", "1", "2")), [{"BOKL": "", "PBPL": "5", "AIGR": "1"}, {"BOKL": "9", "PBPL": "6", "AIGR": ""}])
        self.assertEqual(index, {("9", "1"): {"0", "2"}})

    def test_removing_the_last_play_of_a_group_empties_it(self):
        # group 1 keeps play 2; group 7 (plays 3 and 4) is left with nothing
        self.assertEqual(PG.emptied_by(self.index, ["9"], {"1", "2", "3", "4"}, {"1", "2"}), {"7": ["3", "4"]})

    def test_a_group_that_keeps_a_play_is_not_emptied(self):
        self.assertEqual(PG.emptied_by(self.index, ["9"], {"1", "2", "3", "4"}, {"1", "2", "4"}), {})          # 4 still holds group 7, 2 still holds group 1
        self.assertEqual(PG.emptied_by(self.index, ["9"], {"1", "2", "3", "4"}, {"1", "2", "3"}), {})            # 3 still holds group 7

    def test_groups_the_book_never_had_are_not_blamed(self):
        # a book with no play in group 7 at all (a broken or custom book): taking plays out cannot "empty" it
        self.assertEqual(PG.emptied_by(self.index, ["9"], {"1", "2"}, {"1"}), {"1": ["2"]})

    def test_a_book_the_index_does_not_know_says_nothing(self):
        self.assertEqual(PG.emptied_by(self.index, ["77"], {"1", "2"}, set()), {})
        self.assertEqual(PG.emptied_by({}, ["9"], {"1"}, set()), {})

    def test_a_custom_book_uses_the_groups_of_the_book_it_is_based_on(self):
        self.assertEqual(PG.emptied_by(self.index, ["3", "9"], {"1", "2", "3", "4"}, {"1", "2"}), {"7": ["3", "4"]})          # book 3 has no rows of its own: book 9's are used
        self.assertEqual(PG.all_groups(self.index, ["3", "9"]), {"0", "1", "7"})

    def test_groups_come_out_in_numeric_order(self):
        index = PG.index_rows(pbai(("9", "1", "10"), ("9", "2", "9"), ("9", "3", "2")))
        self.assertEqual(list(PG.emptied_by(index, ["9"], {"1", "2", "3"}, set())), ["2", "9", "10"])


def toy_book(with_groups=True, extra_save_pbai=()):
    """A defensive playbook 5: sets 50 (base 4-3) and 51 (dime); plays 500/501 base, 510/511 dime. Group 0 = base plays, 1 = both, 7 = dime only."""
    game = {
        "plab": [{"PBGI": "5", "BGID": "5", "BOFF": "0", "BNAM": "Test Defense", "BORD": "5"}],
        "pbfm": [{"PBFM": "200", "name": "4-3"}, {"PBFM": "201", "name": "Nickel"}],
        "setl": [{"SETL": "50", "name": "4-3 Normal"}, {"SETL": "51", "name": "Dime"}],
        "pbpl": [{"SETL": "50", "PLYL": "500", "name": "Cover 3", "PLYT": "47"}, {"SETL": "50", "PLYL": "501", "name": "Cover 1", "PLYT": "47"},
                 {"SETL": "51", "PLYL": "510", "name": "Dime Cover 2", "PLYT": "47"}, {"SETL": "51", "PLYL": "511", "name": "Dime Blitz", "PLYT": "47"}],
    }
    if with_groups:
        game["pbai"] = pbai(("5", "500", "0"), ("5", "501", "0"), ("5", "501", "1"), ("5", "510", "1"), ("5", "510", "7"), ("5", "511", "7"))
    save = {
        "pgfm": [{"BOKL": "5", "PBFM": "200", "SRFM": "200"}, {"BOKL": "5", "PBFM": "201", "SRFM": "201"}],
        "pgsl": [{"BOKL": "5", "SETL": "50", "PBFM": "200"}, {"BOKL": "5", "SETL": "51", "PBFM": "201"}],
        "pgss": [{"BOKL": "5", "SETL": "50"}, {"BOKL": "5", "SETL": "51"}],
        "pgpl": [{"BOKL": "5", "SETL": "50", "PLYL": "500", "PLTP": "47"}, {"BOKL": "5", "SETL": "50", "PLYL": "501", "PLTP": "47"},
                 {"BOKL": "5", "SETL": "51", "PLYL": "510", "PLTP": "47"}, {"BOKL": "5", "SETL": "51", "PLYL": "511", "PLTP": "47"}],
        "pbai": list(extra_save_pbai),
    }
    return guiHC09.PlaybookData(game, save, [])


class PlaybookRemoveTests(unittest.TestCase):
    def test_removing_every_dime_play_is_refused_and_names_what_to_keep(self):
        data = toy_book()
        before = {t: list(r) for t, r in data.tables.items()}
        plan = data.plan_remove("5", [("51", "510"), ("51", "511")])
        self.assertTrue(plan["error"])
        self.assertEqual(plan["groups"], {"7": ["510", "511"]})                     # group 1 keeps play 501
        self.assertIn("Nothing was removed", plan["error"])
        self.assertIn("group 7", plan["error"])
        self.assertIn("Dime Cover 2", plan["error"])
        self.assertIn("Dime Blitz", plan["error"])
        self.assertIn("Ask Coach", plan["error"])
        self.assertEqual(data.tables, before)                                   # a plan changes nothing

    def test_removing_all_but_one_dime_play_is_fine(self):
        data = toy_book()
        plan = data.plan_remove("5", [("51", "510")])
        self.assertIsNone(plan["error"], plan["error"])
        self.assertTrue(plan["groups_checked"])
        self.assertEqual(plan["rows"]["PGPL"], [("5", "51", "510")])
        self.assertEqual(data.apply_removal(plan), 1)

    def test_a_play_in_another_group_does_not_save_a_group(self):
        data = toy_book()
        # 500 and 501 are base plays: taking both out leaves group 0 empty (the dime plays are in groups 1 and 7 only)
        plan = data.plan_remove("5", [("50", "500"), ("50", "501")])
        self.assertEqual(plan["groups"], {"0": ["500", "501"]})

    def test_a_custom_play_with_rows_in_the_save_keeps_its_group_alive(self):
        # an added play 900 with group-7 rows of its own in the save: the dime plays can go
        data = toy_book(extra_save_pbai=pbai(("5", "900", "7"), ("5", "900", "1")))
        data.tables["PGPL"].append({"BOKL": "5", "SETL": "51", "PLYL": "900", "PLTP": "47"})
        data._index_structure()
        plan = data.plan_remove("5", [("51", "510"), ("51", "511")])
        self.assertIsNone(plan["error"], plan["error"])

    def test_without_the_games_groups_the_removal_goes_ahead_and_says_it_was_not_checked(self):
        data = toy_book(with_groups=False)
        plan = data.plan_remove("5", [("51", "510"), ("51", "511")])
        self.assertIsNone(plan["error"], plan["error"])
        self.assertFalse(plan["groups_checked"])

    def test_a_custom_playbook_is_checked_against_the_one_it_is_based_on(self):
        data = toy_book()
        # custom playbook 3 is based on 5 (PLAB.PBPR) and holds the dime plays
        data.tables["PLAB"].append({"PBGI": "3", "BGID": "3", "BOFF": "0", "BNAM": "Mine", "BORD": "0", "PBPR": "5"})
        for st, pl in (("50", "500"), ("51", "510"), ("51", "511")):
            data.tables["PGPL"].append({"BOKL": "3", "SETL": st, "PLYL": pl, "PLTP": "47"})
        for st, f in (("50", "200"), ("51", "201")):
            data.tables["PGSS"].append({"BOKL": "3", "SETL": st})
            data.tables["PGSL"].append({"BOKL": "3", "SETL": st, "PBFM": f})
        for f in ("200", "201"):
            data.tables["PGFM"].append({"BOKL": "3", "PBFM": f, "SRFM": f})
        data._index_structure()
        self.assertEqual(data.group_keys("3"), ["3", "5"])
        plan = data.plan_remove("3", [("51", "510"), ("51", "511")])
        self.assertIn("7", plan.get("groups", {}))
        # ... and the stock book itself is not affected by the custom one's plays
        self.assertIsNone(data.plan_remove("5", [("51", "510")])["error"])

    def test_special_teams_and_missing_plays_are_still_handled_first(self):
        data = toy_book()
        plan = data.plan_remove("5", [("51", "999")])
        self.assertIn("not in this playbook", plan["error"])
        self.assertNotIn("groups", plan)


class ShippedDataTests(unittest.TestCase):
    """On the game's real tables when the editor's cache has them (not in a fresh checkout): the tester's removal and the rule every shipped playbook follows."""

    def setUp(self):
        base = REPO / ".hc09_gamedata_cache"
        self.pbai_path, self.setp_path, self.plab_path = base / "plays" / "pbai_qkl_boot_40.csv", base / "plays" / "setp_qkl_boot_40.csv", base / "playbooks" / "plab.csv"
        if not (self.pbai_path.is_file() and self.setp_path.is_file() and self.plab_path.is_file()):
            self.skipTest("the game's tables are not cached here")

    @staticmethod
    def read(path):
        with open(path, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def test_every_shipped_book_has_a_play_in_every_group_of_its_side_and_dime_removal_is_refused(self):
        rows, setp, plab = self.read(self.pbai_path), self.read(self.setp_path), self.read(self.plab_path)
        side = {r["PBGI"]: r["BOFF"] for r in plab}
        index = PG.index_rows(rows)
        plays, set_of = {}, {}
        for r in rows:
            plays.setdefault(r["BOKL"], set()).add(r["PBPL"])
            set_of.setdefault(r["BOKL"], {})[r["PBPL"]] = r["SETL"]
        for off in ("0", "1"):
            books = [b for b in plays if side.get(b) == off]
            self.assertTrue(books)
            groups = {b: PG.all_groups(index, [b]) for b in books}
            self.assertEqual(len({frozenset(g) for g in groups.values()}), 1, "every shipped book of a side has the same groups")
        db = {}
        for r in setp:
            if r["EPos"] in {"16", "17", "18"}:
                db[r["SETL"]] = db.get(r["SETL"], 0) + 1
        dime = {s for s, n in db.items() if n >= 6}
        refused = 0
        for b in (b for b in plays if side.get(b) == "0"):
            gone = {p for p in plays[b] if set_of[b][p] in dime}
            if gone and PG.emptied_by(index, [b], plays[b], plays[b] - gone):
                refused += 1
        self.assertGreater(refused, 30, "taking out every dime play empties a group in nearly every shipped defensive book")


if __name__ == "__main__":
    unittest.main()
