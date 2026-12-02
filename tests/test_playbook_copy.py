import unittest
from unittest import mock

import guiHC09


class PlaybookCopyFormationCategoryTests(unittest.TestCase):
    def make_data(self):
        game = {
            "plab": [
                {"PBGI": "1", "BGID": "1", "BOFF": "1", "BNAM": "Source", "BORD": "1"},
                {"PBGI": "2", "BGID": "2", "BOFF": "1", "BNAM": "Target", "BORD": "2"},
            ],
            "pbfm": [
                {"PBFM": "100", "name": "Kickoff"},
                {"PBFM": "101", "name": "Kick Return"},
                {"PBFM": "200", "name": "Split Backs"},
                {"PBFM": "201", "name": "I Form"},
            ],
            "setl": [
                {"SETL": "471", "name": "Onside Kick"},
                {"SETL": "50", "name": "I Form"},
            ],
            "pbpl": [
                {"SETL": "471", "PLYL": "6709", "name": "Onside Kick", "PLYT": "21"},
                {"SETL": "50", "PLYL": "500", "name": "Dive", "PLYT": "1"},
            ],
        }
        save = {
            "pgfm": [
                {"BOKL": "1", "PBFM": "100", "SRFM": "100"},
                {"BOKL": "1", "PBFM": "201", "SRFM": "201"},
                {"BOKL": "2", "PBFM": "101", "SRFM": "101"},
                {"BOKL": "2", "PBFM": "200", "SRFM": "200"},
            ],
            "pgsl": [
                {"BOKL": "1", "SETL": "471", "PBFM": "100"},
                {"BOKL": "1", "SETL": "50", "PBFM": "201"},
            ],
            "pgss": [
                {"BOKL": "1", "SETL": "471"},
                {"BOKL": "1", "SETL": "50"},
            ],
            "pgpl": [
                {"BOKL": "1", "SETL": "471", "PLYL": "6709", "PLTP": "21"},
                {"BOKL": "1", "SETL": "50", "PLYL": "500", "PLTP": "1"},
            ],
        }
        return guiHC09.PlaybookData(game, save, [])

    def test_applied_copy_records_exact_playbook_link_rows(self):
        data = self.make_data()
        data.formation_sets[("1", "100")] = ["471"]
        plan = data.plan_copy("1", "2", "formation", "100")

        self.assertIsNone(plan["error"])
        with mock.patch.object(guiHC09.CRASH, "log_playbook_rows") as audit:
            data.apply_plan(plan)

        audit.assert_called_once_with("copy applied", plan["rows"])

    def test_copy_entire_kickoff_formation_preserves_special_teams_link(self):
        data = self.make_data()
        data.formation_sets[("1", "100")] = ["471"]
        plan = data.plan_copy("1", "2", "formation", "100")

        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PGFM"], [
            {"BOKL": "2", "PBFM": "100", "SRFM": "100"}
        ])
        self.assertEqual(plan["rows"]["PGSL"], [
            {"BOKL": "2", "SETL": "471", "PBFM": "100"}
        ])
        self.assertEqual(plan["rows"]["PGPL"], [
            {"BOKL": "2", "SETL": "471", "PLYL": "6709", "PLTP": "21"}
        ])

    def test_entire_formation_copy_rejects_wrong_category_override(self):
        data = self.make_data()
        data.formation_sets[("1", "100")] = ["471"]
        plan = data.plan_copy("1", "2", "formation", "100", into_formation="200")

        self.assertIn("special-teams set", plan["error"])
        self.assertIn("Split Backs", plan["error"])
        self.assertEqual(plan["rows"]["PGSL"], [])
        self.assertEqual(plan["rows"]["PGPL"], [])

    def test_mixed_source_formation_links_cannot_hide_special_teams_mismatch(self):
        data = self.make_data()
        # The same stock set has a valid Kickoff link and a bad Split Backs link.
        data.tables["PGSL"].append({"BOKL": "1", "SETL": "471", "PBFM": "200"})
        data._index_structure()

        plan = data.plan_copy("1", "2", "play", ("471", "6709"), into_formation="200")

        self.assertIn("special-teams set", plan["error"])
        self.assertIn("Split Backs", plan["error"])
        self.assertEqual(plan["rows"]["PGFM"], [])
        self.assertEqual(plan["rows"]["PGSS"], [])
        self.assertEqual(plan["rows"]["PGSL"], [])
        self.assertEqual(plan["rows"]["PGPL"], [])

    def test_matching_mixed_links_are_still_rejected_for_existing_set(self):
        data = self.make_data()
        # Source and target both have the same bad cross-category links.
        data.tables["PGSL"].append({"BOKL": "1", "SETL": "471", "PBFM": "200"})
        data.tables["PGSS"].append({"BOKL": "2", "SETL": "471"})
        data.tables["PGSL"].extend([
            {"BOKL": "2", "SETL": "471", "PBFM": "101"},
            {"BOKL": "2", "SETL": "471", "PBFM": "200"},
        ])
        data._index_structure()

        plan = data.plan_copy("1", "2", "play", ("471", "6709"))

        self.assertIn("linked across special-teams and ordinary formations", plan["error"])
        self.assertEqual(plan["rows"]["PGFM"], [])
        self.assertEqual(plan["rows"]["PGSS"], [])
        self.assertEqual(plan["rows"]["PGSL"], [])
        self.assertEqual(plan["rows"]["PGPL"], [])

    def test_copy_into_existing_mislinked_set_is_rejected_without_rows(self):
        data = self.make_data()
        # Target already owns this set, but has it linked to an ordinary formation.
        data.tables["PGSS"].append({"BOKL": "2", "SETL": "471"})
        data.tables["PGSL"].append({"BOKL": "2", "SETL": "471", "PBFM": "200"})
        data.tables["PGPL"].append({"BOKL": "2", "SETL": "471", "PLYL": "6709", "PLTP": "21"})
        data._index_structure()

        plan = data.plan_copy("1", "2", "play", ("471", "6709"))

        self.assertIn("source formation categories", plan["error"])
        self.assertIn("target's existing formation links", plan["error"])
        self.assertEqual(plan["rows"]["PGFM"], [])
        self.assertEqual(plan["rows"]["PGSS"], [])
        self.assertEqual(plan["rows"]["PGSL"], [])
        self.assertEqual(plan["rows"]["PGPL"], [])

    def test_copy_entire_ordinary_formation_maps_to_ordinary_target(self):
        data = self.make_data()
        data.formation_sets[("1", "201")] = ["50"]
        plan = data.plan_copy("1", "2", "formation", "201")

        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PGFM"], [
            {"BOKL": "2", "PBFM": "201", "SRFM": "201"}
        ])
        self.assertEqual(plan["rows"]["PGSL"], [
            {"BOKL": "2", "SETL": "50", "PBFM": "201"}
        ])
        self.assertEqual(plan["rows"]["PGPL"], [
            {"BOKL": "2", "SETL": "50", "PLYL": "500", "PLTP": "1"}
        ])

    def test_copy_entire_kick_return_formation_is_allowed(self):
        data = self.make_data()
        data.formation_sets[("1", "101")] = ["471"]
        plan = data.plan_copy("1", "2", "formation", "101")

        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PGSL"], [
            {"BOKL": "2", "SETL": "471", "PBFM": "101"}
        ])

    def test_mixed_stock_set_links_are_reported_even_without_consensus(self):
        data = self.make_data()
        data.tables["PGSL"].append({"BOKL": "1", "SETL": "471", "PBFM": "200"})
        data._index_structure()

        warnings = data.stock_set_category_warnings()

        mixed = [w for w in warnings if w.get("kind") == "mixed-links"]
        self.assertEqual(len(mixed), 1)
        self.assertEqual(mixed[0]["book"], "1")
        self.assertEqual(mixed[0]["set"], "471")
        self.assertEqual(mixed[0]["actual"], "mixed")
        self.assertEqual(set(mixed[0]["formations"]), {"Kickoff", "Split Backs"})
        # Diagnostics are read-only.
        self.assertEqual(
            [r for r in data.tables["PGSL"] if r["BOKL"] == "1" and r["SETL"] == "471"],
            [{"BOKL": "1", "SETL": "471", "PBFM": "100"},
             {"BOKL": "1", "SETL": "471", "PBFM": "200"}],
        )

    def test_stock_set_category_outlier_is_reported_read_only(self):
        data = self.make_data()
        for book in ("3", "4", "5"):
            data.book_side[book] = "Offense"
            data.book_names[book] = [f"Book {book}"]
            data.tables["PGFM"].append({"BOKL": book, "PBFM": "100", "SRFM": "100"})
            data.tables["PGSL"].append({"BOKL": book, "SETL": "471", "PBFM": "100"})
        data.tables["PGSL"].append({"BOKL": "2", "SETL": "471", "PBFM": "200"})
        data._index_structure()

        warnings = data.stock_set_category_warnings()

        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0]["book"], "2")
        self.assertEqual(warnings[0]["set"], "471")
        self.assertEqual(warnings[0]["expected"], "special-teams")
        self.assertEqual(warnings[0]["actual"], "ordinary")
        self.assertEqual(warnings[0]["formations"], ["Split Backs"])

    def test_special_teams_play_cannot_be_put_under_split_backs(self):
        data = self.make_data()
        plan = data.plan_copy("1", "2", "play", ("471", "6709"), into_formation="200")

        self.assertIn("special-teams set", plan["error"])
        self.assertIn('Split Backs', plan["error"])
        self.assertEqual(plan["rows"]["PGPL"], [])
        self.assertEqual(plan["rows"]["PGSL"], [])

    def test_special_teams_play_can_be_put_under_kick_return(self):
        data = self.make_data()
        plan = data.plan_copy("1", "2", "play", ("471", "6709"), into_formation="101")

        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PGSL"], [
            {"BOKL": "2", "SETL": "471", "PBFM": "101"}
        ])

    def test_ordinary_play_cannot_be_put_under_kickoff(self):
        data = self.make_data()
        plan = data.plan_copy("1", "2", "play", ("50", "500"), into_formation="101")

        self.assertIn("ordinary set", plan["error"])
        self.assertIn("Kick Return", plan["error"])
        self.assertEqual(plan["rows"]["PGPL"], [])

    def test_ordinary_play_can_be_put_under_split_backs(self):
        data = self.make_data()
        plan = data.plan_copy("1", "2", "play", ("50", "500"), into_formation="200")

        self.assertIsNone(plan["error"])
        self.assertEqual(plan["rows"]["PGSL"], [
            {"BOKL": "2", "SETL": "50", "PBFM": "200"}
        ])


    def test_removing_one_play_preserves_shared_set_and_all_formation_links(self):
        data = self.make_data()
        # The same ordinary set is linked to two formations and contains two plays.
        data.tables["PGFM"].append({"BOKL": "1", "PBFM": "200", "SRFM": "200"})
        data.tables["PGSL"].append({"BOKL": "1", "SETL": "50", "PBFM": "200"})
        data.tables["PGPL"].append({
            "BOKL": "1", "SETL": "50", "PLYL": "501", "PLTP": "1",
        })
        data._index_structure()

        first = data.plan_remove("1", [("50", "500")])
        self.assertIsNone(first["error"])
        self.assertEqual(first["sets"], [])
        self.assertEqual(first["rows"]["PGSL"], [])
        self.assertEqual(first["rows"]["PGSS"], [])
        self.assertEqual(data.apply_removal(first), 1)

        self.assertEqual(
            [r["PLYL"] for r in data.tables["PGPL"] if r["BOKL"] == "1" and r["SETL"] == "50"],
            ["501"],
        )
        self.assertEqual(
            {(r["SETL"], r["PBFM"]) for r in data.tables["PGSL"] if r["BOKL"] == "1"},
            {("50", "201"), ("50", "200"), ("471", "100")},
        )
        self.assertIn({"BOKL": "1", "SETL": "50"}, data.tables["PGSS"])

        # Removing the final play removes both formation links, but only the
        # formations that have no other sets.
        final = data.plan_remove("1", [("50", "501")])
        self.assertIsNone(final["error"])
        self.assertEqual(set(final["rows"]["PGSL"]), {
            ("1", "50", "201"), ("1", "50", "200"),
        })
        self.assertEqual(set(final["rows"]["PGFM"]), {
            ("1", "201"), ("1", "200"),
        })
        self.assertEqual(data.apply_removal(final), 1)
        self.assertFalse(any(r["BOKL"] == "1" and r["SETL"] == "50" for r in data.tables["PGSL"]))
        self.assertFalse(any(r["BOKL"] == "1" and r["SETL"] == "50" for r in data.tables["PGSS"]))
        self.assertFalse(any(r["BOKL"] == "1" and r["PBFM"] in {"201", "200"} for r in data.tables["PGFM"]))

    def test_special_teams_play_is_not_removed(self):
        data = self.make_data()
        plan = data.plan_remove("1", [("471", "6709")])

        self.assertIn(("471", "6709"), plan["special"])
        self.assertIsNotNone(plan["error"])
        self.assertEqual(plan["rows"]["PGPL"], [])


class PlaybookCopySizeWarningTests(unittest.TestCase):
    """Copying plays past what any shipped playbook holds (guiHC09.PLAYBOOK_STOCK_MAX) warns and asks, and never refuses."""

    def make_data(self, side="1", src_plays=10, tgt_set_plays=10, tgt_other_plays=0):
        """Playbook 1 (the source) has set 50 with src_plays plays, playbook 2 (the target) the same set with tgt_set_plays plays of its own and tgt_other_plays more in sets 60-69."""
        game = {
            "plab": [
                {"PBGI": "1", "BGID": "1", "BOFF": side, "BNAM": "Source", "BORD": "1"},
                {"PBGI": "2", "BGID": "2", "BOFF": side, "BNAM": "Target", "BORD": "2"},
            ],
            "pbfm": [{"PBFM": "200", "name": "Split Backs"}],
            "setl": [{"SETL": "50", "name": "Normal"}],
            "pbpl": [{"SETL": "50", "PLYL": str(1000 + i), "name": f"Src {i}", "PLYT": "1"} for i in range(src_plays)],
        }
        save = {
            "pgfm": [{"BOKL": "1", "PBFM": "200", "SRFM": "200"}, {"BOKL": "2", "PBFM": "200", "SRFM": "200"}],
            "pgsl": [{"BOKL": "1", "SETL": "50", "PBFM": "200"}, {"BOKL": "2", "SETL": "50", "PBFM": "200"}],
            "pgss": [{"BOKL": "1", "SETL": "50"}, {"BOKL": "2", "SETL": "50"}],
            "pgpl": [{"BOKL": "1", "SETL": "50", "PLYL": str(1000 + i), "PLTP": "1"} for i in range(src_plays)]
                    + [{"BOKL": "2", "SETL": "50", "PLYL": str(2000 + i), "PLTP": "1"} for i in range(tgt_set_plays)]
                    + [{"BOKL": "2", "SETL": str(60 + i % 10), "PLYL": str(3000 + i), "PLTP": "1"} for i in range(tgt_other_plays)],
        }
        return guiHC09.PlaybookData(game, save, [])

    def test_stock_maxima_are_the_measured_ones(self):
        self.assertEqual(guiHC09.PLAYBOOK_STOCK_MAX, {"Offense": {"plays": 177, "set_plays": 25}, "Defense": {"plays": 100, "set_plays": 18}})

    def test_a_copy_that_stays_inside_the_stock_numbers_has_no_warning(self):
        plan = self.make_data(src_plays=10, tgt_set_plays=10).plan_copy("1", "2", "set", "50")
        self.assertIsNone(plan["error"])
        self.assertEqual(plan["warnings"], [])

    def test_a_set_past_25_plays_warns_and_names_it(self):
        data = self.make_data(src_plays=12, tgt_set_plays=20)
        plan = data.plan_copy("1", "2", "set", "50")
        self.assertIsNone(plan["error"])
        self.assertEqual(len(plan["warnings"]), 1)
        self.assertIn('"Normal" (32 plays)', plan["warnings"][0])
        self.assertIn("25", plan["warnings"][0])
        self.assertEqual(plan["new_plays"], 12)                         # nothing is refused or trimmed

    def test_exactly_25_plays_in_a_set_is_fine(self):
        plan = self.make_data(src_plays=5, tgt_set_plays=20).plan_copy("1", "2", "set", "50")
        self.assertEqual(plan["warnings"], [])

    def test_a_book_past_177_plays_warns_about_the_total(self):
        data = self.make_data(src_plays=10, tgt_set_plays=0, tgt_other_plays=170)
        plan = data.plan_copy("1", "2", "set", "50")
        self.assertIsNone(plan["error"])
        self.assertEqual(len(plan["warnings"]), 1)
        self.assertIn("180 plays", plan["warnings"][0])
        self.assertIn("177", plan["warnings"][0])

    def test_177_plays_in_all_is_fine(self):
        plan = self.make_data(src_plays=7, tgt_set_plays=0, tgt_other_plays=170).plan_copy("1", "2", "set", "50")
        self.assertEqual(plan["warnings"], [])

    def test_both_numbers_can_warn_together(self):
        data = self.make_data(src_plays=12, tgt_set_plays=20, tgt_other_plays=150)
        plan = data.plan_copy("1", "2", "set", "50")
        self.assertEqual(len(plan["warnings"]), 2)

    def test_a_defensive_book_has_its_own_smaller_numbers(self):
        data = self.make_data(side="0", src_plays=10, tgt_set_plays=10)
        plan = data.plan_copy("1", "2", "set", "50")
        self.assertEqual(len(plan["warnings"]), 1)                       # 20 plays in a set; no shipped defensive set has more than 18
        self.assertIn("18", plan["warnings"][0])
        self.assertIn("defensive set", plan["warnings"][0])
        self.assertEqual(self.make_data(side="0", src_plays=5, tgt_set_plays=10).plan_copy("1", "2", "set", "50")["warnings"], [])

    def test_a_refused_copy_has_no_warning_text(self):
        plan = self.make_data().plan_copy("1", "1", "set", "50")
        self.assertIsNotNone(plan["error"])
        self.assertEqual(plan["warnings"], [])

    def test_the_helper_says_nothing_for_an_unknown_side_or_no_rows(self):
        data = self.make_data()
        self.assertEqual(data.size_warnings("2", []), [])
        self.assertEqual(data.size_warnings("99", [{"SETL": "50"}] * 300), [])

    def _fake_window(self, plan, applied):
        from types import SimpleNamespace
        return SimpleNamespace(_plan=plan, on_apply=lambda p: applied.append(p) or 12, data=SimpleNamespace(book_label=lambda b: b), _update_target_label=lambda: None,
                               _fill_into=lambda: None, _on_pick=lambda: None, lbl_done=mock.Mock())

    def test_the_window_asks_before_adding_and_a_no_adds_nothing(self):
        plan = self.make_data(src_plays=12, tgt_set_plays=20).plan_copy("1", "2", "set", "50")
        applied = []
        fake = self._fake_window(plan, applied)
        with mock.patch.object(guiHC09.messagebox, "askyesno", return_value=False) as ask:
            guiHC09.PlaybookCopyDialog._add(fake)
        ask.assert_called_once()
        self.assertIn("Add them anyway?", ask.call_args.args[1])
        self.assertIn(guiHC09.PLAYBOOK_SIZE_NOTE, ask.call_args.args[1])
        self.assertEqual(applied, [])
        with mock.patch.object(guiHC09.messagebox, "askyesno", return_value=True):
            guiHC09.PlaybookCopyDialog._add(fake)
        self.assertEqual(applied, [plan])

    def test_the_window_does_not_ask_when_there_is_nothing_to_warn_about(self):
        plan = self.make_data().plan_copy("1", "2", "set", "50")
        applied = []
        fake = self._fake_window(plan, applied)
        with mock.patch.object(guiHC09.messagebox, "askyesno") as ask:
            guiHC09.PlaybookCopyDialog._add(fake)
        ask.assert_not_called()
        self.assertEqual(applied, [plan])


if __name__ == "__main__":
    unittest.main()
