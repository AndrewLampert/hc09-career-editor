"""A play copied into a playbook gets the play groups (PBAI rows) it has in the playbook it comes from, filed under the target playbook, in the save's PBAI table, within the room that table has
(300 rows). Before, a copy added only the link rows, so the game had no groups for the play in its new playbook and Ask Coach never suggested it (a tester's finding, 2026-12-02)."""
import unittest

import guiHC09
import hc09_playgroups as PG


def ai(bokl, plyl, group, prct="10", setl="0"):
    return {"BOKL": bokl, "PBPL": plyl, "SETL": setl, "AIGR": group, "PLYT": "47", "PLF_": "0", "vpos": "0", "prct": prct}


def toy(save_pbai=(), with_table=True, extra_plab=(), with_own_lists=True):
    """Two shipped defensive playbooks. 5: sets 50 (4-3: plays 500, 501) and 51 (Nickel: 510). 6: set 52 (Nickel: 520, 521). The game's groups: 500 in 1 and 2, 501 in 3, 510 in 4 (book 5);
    520 in 7 (weight 40), 1 (10) and 3 (5), 521 in 8 (book 6)."""
    game = {
        "plab": [{"PBGI": "5", "BGID": "5", "BOFF": "0", "BNAM": "Test Defense", "BORD": "5"}, {"PBGI": "6", "BGID": "6", "BOFF": "0", "BNAM": "Other Defense", "BORD": "6"}],
        "pbfm": [{"PBFM": "200", "name": "4-3"}, {"PBFM": "201", "name": "Nickel"}],
        "setl": [{"SETL": "50", "name": "4-3 Normal"}, {"SETL": "51", "name": "Nickel Normal"}, {"SETL": "52", "name": "Nickel Wide"}],
        "pbpl": [{"SETL": "50", "PLYL": "500", "name": "Cover 3", "PLYT": "47"}, {"SETL": "50", "PLYL": "501", "name": "Cover 1", "PLYT": "47"},
                 {"SETL": "51", "PLYL": "510", "name": "Nickel Cover 2", "PLYT": "47"},
                 {"SETL": "52", "PLYL": "520", "name": "Nickel Blitz", "PLYT": "47"}, {"SETL": "52", "PLYL": "521", "name": "Nickel Zone", "PLYT": "47"}],
        "pbai": [ai("5", "500", "1"), ai("5", "500", "2"), ai("5", "501", "3"), ai("5", "510", "4"),
                 ai("6", "520", "1", "10"), ai("6", "520", "7", "40"), ai("6", "520", "3", "5"), ai("6", "521", "8", "2")],
        "pppn": [{"BOKL": b, "PLYL": p, "PPPM": ""} for b, p in (("5", "500"), ("5", "501"), ("5", "510"), ("6", "520"), ("6", "521"))],     # the playbooks' own plays
    }
    save = {
        "pgfm": [{"BOKL": "5", "PBFM": "200", "SRFM": "200"}, {"BOKL": "5", "PBFM": "201", "SRFM": "201"}, {"BOKL": "6", "PBFM": "201", "SRFM": "201"}],
        "pgsl": [{"BOKL": "5", "SETL": "50", "PBFM": "200"}, {"BOKL": "5", "SETL": "51", "PBFM": "201"}, {"BOKL": "6", "SETL": "52", "PBFM": "201"}],
        "pgss": [{"BOKL": "5", "SETL": "50"}, {"BOKL": "5", "SETL": "51"}, {"BOKL": "6", "SETL": "52"}],
        "pgpl": [{"BOKL": "5", "SETL": "50", "PLYL": "500", "PLTP": "47"}, {"BOKL": "5", "SETL": "50", "PLYL": "501", "PLTP": "47"},
                 {"BOKL": "5", "SETL": "51", "PLYL": "510", "PLTP": "47"},
                 {"BOKL": "6", "SETL": "52", "PLYL": "520", "PLTP": "47"}, {"BOKL": "6", "SETL": "52", "PLYL": "521", "PLTP": "47"}],
        "plab": list(extra_plab),
    }
    if with_table:
        save["pbai"] = [dict(r) for r in save_pbai]
    if not with_own_lists:
        game.pop("pppn")
    return guiHC09.PlaybookData(game, save, [])


class PureTests(unittest.TestCase):
    def test_source_rows_one_per_group_heaviest_first_first_key_wins(self):
        rows = [ai("9", "1", "4", "5"), ai("9", "1", "2", "30"), ai("3", "1", "2", "99"), ai("3", "1", "6", "1"), ai("9", "2", "4", "50")]
        got = PG.source_rows(rows, ["9", "3"], "1")
        self.assertEqual([(r["BOKL"], r["AIGR"], r["prct"]) for r in got], [("9", "2", "30"), ("9", "4", "5"), ("3", "6", "1")])

    def test_copy_rows_keeps_every_column_but_the_playbook(self):
        self.assertEqual(PG.copy_rows([ai("9", "1", "4", "5", setl="77")], "5"), [ai("5", "1", "4", "5", setl="77")])

    def test_share_rows_gives_every_play_one_row_before_any_play_a_second(self):
        self.assertEqual(PG.share_rows([[1, 2, 3], [4], [5, 6]], 4), [[1, 2], [4], [5]])
        self.assertEqual(PG.share_rows([[1, 2], [3, 4]], 0), [[], []])
        self.assertEqual(PG.share_rows([[1, 2], [3]], 99), [[1, 2], [3]])


class CopyTests(unittest.TestCase):
    def test_a_copied_set_brings_its_plays_groups_under_the_target_heaviest_first(self):
        data = toy()
        plan = data.plan_copy("6", "5", "set", "52")
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual([(r["BOKL"], r["PBPL"], r["AIGR"], r["prct"]) for r in plan["rows"]["PBAI"]],
                         [("5", "520", "7", "40"), ("5", "520", "1", "10"), ("5", "520", "3", "5"), ("5", "521", "8", "2")])
        self.assertEqual((plan["group_plays"], plan["group_no_room"], plan["group_no_source"], plan["group_rows_left_out"]), (2, 0, 0, 0))
        data.apply_plan(plan)
        self.assertIn("PBAI", data.dirty_tables)
        self.assertEqual(data.play_groups[("5", "520")], {"7", "1", "3"})

    def test_a_play_the_target_already_has_groups_for_gets_none(self):
        data = toy(save_pbai=[ai("5", "520", "7")])                  # copied before
        plan = data.plan_copy("6", "5", "set", "52")
        self.assertEqual([r["PBPL"] for r in plan["rows"]["PBAI"]], ["521"])

    def test_a_save_without_the_table_writes_no_groups_and_says_so(self):
        data = toy(with_table=False)
        plan = data.plan_copy("6", "5", "set", "52")
        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PBAI"], [])
        self.assertFalse(plan["groups_written"])
        data.apply_plan(plan)
        self.assertNotIn("PBAI", data.dirty_tables)

    def test_without_the_games_own_playbook_lists_a_copy_writes_no_groups_and_says_why(self):
        data = toy(with_own_lists=False)
        self.assertTrue(data.can_write_groups)
        plan = data.plan_copy("6", "5", "set", "52")
        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PBAI"], [])
        self.assertFalse(plan["groups_written"])
        self.assertTrue(plan["groups_unread"])
        data.apply_plan(plan)
        self.assertNotIn("PBAI", data.dirty_tables)
        text = guiHC09.PlaybookCopyDialog._groups_text(None, dict(plan, new_plays=1))
        self.assertIn("could not be read", text)
        self.assertIn("Ask Coach will not suggest", text)

    def test_the_rows_stay_inside_the_room_of_the_save_table(self):
        full = [ai("9", str(1000 + i), "1") for i in range(guiHC09.PLAYBOOK_GROUP_ROWS_FOR_COPIES - 1)]       # one row of room left
        plan = toy(save_pbai=full).plan_copy("6", "5", "set", "52")
        self.assertEqual([(r["PBPL"], r["AIGR"]) for r in plan["rows"]["PBAI"]], [("520", "7")])
        self.assertEqual((plan["group_plays"], plan["group_no_room"], plan["group_rows_left_out"]), (1, 1, 3))

    def test_a_full_table_gets_nothing_and_the_copy_still_goes_ahead(self):
        full = [ai("9", str(1000 + i), "1") for i in range(guiHC09.PLAYBOOK_GROUP_ROWS_CAP)]
        plan = toy(save_pbai=full).plan_copy("6", "5", "set", "52")
        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PBAI"], [])
        self.assertEqual(plan["group_no_room"], 2)
        self.assertEqual(len(plan["rows"]["PGPL"]), 2)

    def test_a_custom_playbook_files_the_rows_under_the_playbook_it_is_based_on(self):
        data = toy(extra_plab=[{"PBGI": "3", "BGID": "3", "BOFF": "0", "BNAM": "Mine", "BORD": "0", "PBPR": "5"}])
        for st, f in (("50", "200"),):
            data.tables["PGFM"].append({"BOKL": "3", "PBFM": f, "SRFM": f})
            data.tables["PGSS"].append({"BOKL": "3", "SETL": st})
            data.tables["PGSL"].append({"BOKL": "3", "SETL": st, "PBFM": f})
        data.tables["PGPL"].append({"BOKL": "3", "SETL": "50", "PLYL": "500", "PLTP": "47"})
        data.tables["PGFM"].append({"BOKL": "3", "PBFM": "201", "SRFM": "201"})
        data._index_structure()
        plan = data.plan_copy("6", "3", "set", "52")
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual({r["BOKL"] for r in plan["rows"]["PBAI"]}, {"5"})

    def test_the_copy_window_names_the_groups(self):
        data = toy()
        plan = data.plan_copy("6", "5", "set", "52")
        text = guiHC09.PlaybookCopyDialog._groups_text(type("D", (), {"data": data})(), plan)
        self.assertIn("The 2 copied plays get the play groups they have in", text)
        self.assertIn("Ask Coach", text)
        plan = toy(save_pbai=[ai("9", str(1000 + i), "1") for i in range(guiHC09.PLAYBOOK_GROUP_ROWS_CAP)]).plan_copy("6", "5", "set", "52")
        text = guiHC09.PlaybookCopyDialog._groups_text(type("D", (), {"data": data})(), plan)
        self.assertIn("room for the play groups of 0 of the 2 copied plays", text)


class RemoveTests(unittest.TestCase):
    def copied(self):
        data = toy()
        data.apply_plan(data.plan_copy("6", "5", "set", "52"))
        return data

    def test_removing_a_copied_play_takes_its_rows_out(self):
        data = self.copied()
        plan = data.plan_remove("5", [("52", "520")])
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual(plan["rows"]["PBAI"], [("5", "520")])
        data.apply_removal(plan)
        self.assertEqual([r["PBPL"] for r in data.tables["PBAI"]], ["521"])

    def test_removing_an_own_play_touches_no_save_rows(self):
        data = self.copied()
        plan = data.plan_remove("5", [("50", "501")])
        self.assertEqual(plan["rows"]["PBAI"], [])

    def test_a_group_only_copied_plays_brought_is_not_required(self):
        data = self.copied()                                         # 521 brought group 8, which the playbook's own plays do not have
        plan = data.plan_remove("5", [("52", "521")])
        self.assertIsNone(plan["error"], plan["error"])

    def test_a_copied_play_keeps_a_group_filled(self):
        data = self.copied()                                         # 520 is in group 3 too: 501 (the playbook's own play of group 3) may go
        self.assertIsNone(data.plan_remove("5", [("50", "501")])["error"])
        self.assertIsNotNone(toy().plan_remove("5", [("50", "501")])["error"])      # without the copy, group 3 would be emptied

    def test_rows_stay_while_another_playbook_on_the_same_key_holds_the_play(self):
        data = toy(extra_plab=[{"PBGI": "3", "BGID": "3", "BOFF": "0", "BNAM": "Mine", "BORD": "0", "PBPR": "5"}],
                   save_pbai=[ai("5", "520", "7")])
        for t, row in (("PGFM", {"BOKL": "3", "PBFM": "201", "SRFM": "201"}), ("PGSS", {"BOKL": "3", "SETL": "52"}), ("PGSL", {"BOKL": "3", "SETL": "52", "PBFM": "201"}),
                       ("PGPL", {"BOKL": "3", "SETL": "52", "PLYL": "520", "PLTP": "47"}),
                       ("PGSS", {"BOKL": "5", "SETL": "52"}), ("PGSL", {"BOKL": "5", "SETL": "52", "PBFM": "201"}), ("PGPL", {"BOKL": "5", "SETL": "52", "PLYL": "520", "PLTP": "47"})):
            data.tables[t].append(row)
        data._index_structure()
        self.assertEqual(data.plan_remove("5", [("52", "520")])["rows"]["PBAI"], [])        # the custom playbook 3 (based on 5) still has 520


class RepairTests(unittest.TestCase):
    """Plays copied before copies gave them groups: the playbook's button gives each the groups it has in a shipped playbook of the same side."""

    def old_copy(self):
        data = toy()
        plan = data.plan_copy("6", "5", "set", "52")
        plan["rows"]["PBAI"] = []                                   # as the editor copied before
        data.apply_plan(plan)
        return data

    def test_plays_without_groups_get_them_from_a_shipped_playbook(self):
        plan = self.old_copy().plan_book_groups("5")
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual(plan["plays_without"], 2)
        self.assertEqual([(r["BOKL"], r["PBPL"], r["AIGR"]) for r in plan["rows"]["PBAI"]], [("5", "520", "7"), ("5", "520", "1"), ("5", "520", "3"), ("5", "521", "8")])

    def test_nothing_to_do_says_so(self):
        self.assertIn("already has play groups", toy().plan_book_groups("5")["error"])

    def test_applied_the_groups_count_and_a_second_run_finds_nothing(self):
        data = self.old_copy()
        data.apply_plan(data.plan_book_groups("5"))
        self.assertEqual(data.play_groups[("5", "521")], {"8"})
        self.assertIn("already has play groups", data.plan_book_groups("5")["error"])

    def test_an_own_play_the_game_leaves_without_groups_is_left_alone(self):
        data = self.old_copy()
        data._own_links.add(("5", "520"))                           # as if 520 were one of the playbook's own plays (shipped without groups)
        plan = data.plan_book_groups("5")
        self.assertEqual([r["PBPL"] for r in plan["rows"]["PBAI"]], ["521"])

    def test_without_the_games_playbook_lists_the_repair_is_refused(self):
        data = self.old_copy()
        data._own_links = set()
        self.assertIsNotNone(data.plan_book_groups("5")["error"])

    def test_a_copy_gives_no_groups_to_a_play_that_is_the_targets_own(self):
        data = toy()
        data._own_links.add(("5", "521"))
        plan = data.plan_copy("6", "5", "set", "52")
        self.assertEqual({r["PBPL"] for r in plan["rows"]["PBAI"]}, {"520"})

    def test_a_full_table_is_refused_with_the_reason(self):
        data = self.old_copy()
        data.tables["PBAI"].extend(ai("9", str(1000 + i), "1") for i in range(guiHC09.PLAYBOOK_GROUP_ROWS_FOR_COPIES))
        data._index_structure()
        self.assertIn("no room left", data.plan_book_groups("5")["error"])


if __name__ == "__main__":
    unittest.main()
