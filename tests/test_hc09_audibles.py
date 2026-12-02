"""Each playbook's preset audibles (the game's PBAU table: offensive list FTYP 1, defensive list FTYP 11, slots 1-5) are marked in the Playbooks tab, and Remove selected plays says when one of them
would leave the playbook. Requested by a tester (2026-12-02: 'mark and/or colorize the 0-5 audible plays in every PB')."""
import unittest

import guiHC09
import hc09_playgroups as PG


def pbau(*rows):
    """rows: (BOKL, PLYL, FTYP, slot)"""
    return [{"BOKL": b, "PBPL": p, "FTYP": f, "PBAU": s} for b, p, f, s in rows]


class PureTests(unittest.TestCase):
    def test_only_the_offensive_and_defensive_lists_count_and_slots_are_numbers(self):
        index = PG.audible_index(pbau(("263", "2925", "1", "1"), ("263", "3955", "1", "2"), ("263", "234", "2", "1"), ("295", "6105", "12", "1"), ("316", "800", "11", "5"),
                                      ("316", "801", "11", ""), ("", "802", "11", "1")))
        self.assertEqual(index, {"263": {"2925": 1, "3955": 2}, "316": {"800": 5}})

    def test_a_play_listed_twice_keeps_its_first_slot(self):
        self.assertEqual(PG.audible_index(pbau(("9", "1", "1", "3"), ("9", "1", "1", "4"))), {"9": {"1": 3}})

    def test_the_book_itself_first_then_the_book_it_is_based_on(self):
        index = PG.audible_index(pbau(("9", "1", "1", "1"), ("9", "2", "1", "2"), ("4", "7", "1", "1")))
        self.assertEqual(PG.audibles_of(index, ["4", "9"]), {"7": 1})                         # book 4 has a list of its own
        self.assertEqual(PG.audibles_of(index, ["3", "9"]), {"1": 1, "2": 2})                 # book 3 has none: the parent's
        self.assertEqual(PG.audibles_of(index, ["3", "9"], plays={"2", "8"}), {"2": 2})       # only the plays the book still holds
        self.assertEqual(PG.audibles_of(index, ["3"]), {})
        self.assertEqual(PG.audibles_of({}, ["9"]), {})


def toy_book(with_audibles=True):
    """A defensive playbook 5: sets 50 (4-3) and 51 (dime); plays 500/501 and 510/511. Preset audibles: 500 (#1) and 510 (#2); 511 is only on the special-teams list (FTYP 12, not marked)."""
    game = {
        "plab": [{"PBGI": "5", "BGID": "5", "BOFF": "0", "BNAM": "Test Defense", "BORD": "5"}],
        "pbfm": [{"PBFM": "200", "name": "4-3"}, {"PBFM": "201", "name": "Nickel"}],
        "setl": [{"SETL": "50", "name": "4-3 Normal"}, {"SETL": "51", "name": "Dime"}],
        "pbpl": [{"SETL": "50", "PLYL": "500", "name": "Cover 3", "PLYT": "47"}, {"SETL": "50", "PLYL": "501", "name": "Cover 1", "PLYT": "47"},
                 {"SETL": "51", "PLYL": "510", "name": "Dime Cover 2", "PLYT": "47"}, {"SETL": "51", "PLYL": "511", "name": "Dime Blitz", "PLYT": "47"}],
    }
    if with_audibles:
        game["pbau"] = pbau(("5", "500", "11", "1"), ("5", "510", "11", "2"), ("5", "511", "12", "1"))
    save = {
        "pgfm": [{"BOKL": "5", "PBFM": "200", "SRFM": "200"}, {"BOKL": "5", "PBFM": "201", "SRFM": "201"}],
        "pgsl": [{"BOKL": "5", "SETL": "50", "PBFM": "200"}, {"BOKL": "5", "SETL": "51", "PBFM": "201"}],
        "pgss": [{"BOKL": "5", "SETL": "50"}, {"BOKL": "5", "SETL": "51"}],
        "pgpl": [{"BOKL": "5", "SETL": "50", "PLYL": "500", "PLTP": "47"}, {"BOKL": "5", "SETL": "50", "PLYL": "501", "PLTP": "47"},
                 {"BOKL": "5", "SETL": "51", "PLYL": "510", "PLTP": "47"}, {"BOKL": "5", "SETL": "51", "PLYL": "511", "PLTP": "47"}],
    }
    return guiHC09.PlaybookData(game, save, [])


class PlaybookDataTests(unittest.TestCase):
    def test_a_playbook_lists_its_preset_audibles_by_slot(self):
        self.assertEqual(toy_book().book_audibles("5"), {"500": 1, "510": 2})

    def test_without_the_games_table_nothing_is_marked(self):
        self.assertEqual(toy_book(with_audibles=False).book_audibles("5"), {})

    def test_an_audible_taken_out_is_no_longer_listed(self):
        data = toy_book()
        data.apply_removal(data.plan_remove("5", [("51", "510")]))
        self.assertEqual(data.book_audibles("5"), {"500": 1})

    def test_removing_an_audible_is_said_in_the_plan_and_not_refused(self):
        plan = toy_book().plan_remove("5", [("51", "510")])
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual(plan["audibles"], [(2, "510")])

    def test_removing_plays_that_are_not_audibles_says_nothing(self):
        plan = toy_book().plan_remove("5", [("51", "511")])
        self.assertIsNone(plan["error"], plan["error"])
        self.assertEqual(plan["audibles"], [])

    def test_a_play_that_stays_in_another_set_of_the_book_is_still_an_audible(self):
        data = toy_book()
        data.tables["PGPL"].append({"BOKL": "5", "SETL": "50", "PLYL": "510", "PLTP": "47"})       # the same play in the 4-3 set too
        data._index_structure()
        self.assertEqual(data.plan_remove("5", [("51", "510")])["audibles"], [])

    def test_a_custom_playbook_shows_the_audibles_of_the_one_it_is_based_on_that_it_holds(self):
        data = toy_book()
        data.tables["PLAB"].append({"PBGI": "3", "BGID": "3", "BOFF": "0", "BNAM": "Mine", "BORD": "0", "PBPR": "5"})
        for st, pl in (("50", "500"), ("50", "501"), ("51", "511")):
            data.tables["PGPL"].append({"BOKL": "3", "SETL": st, "PLYL": pl, "PLTP": "47"})
        data._index_structure()
        self.assertEqual(data.book_audibles("3"), {"500": 1})                                   # 510 (#2) is not in the custom playbook


class WordingTests(unittest.TestCase):
    def test_the_copy_window_says_copied_plays_get_the_groups_ask_coach_picks_from(self):
        note = guiHC09.PLAYBOOK_COPY_ASK_COACH_NOTE
        self.assertIn("Ask Coach", note)
        self.assertIn("play groups", note)


if __name__ == "__main__":
    unittest.main()
