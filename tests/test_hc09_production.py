import json
import re
import unittest

import guiHC09 as g
import hc09_production as HP


def table_rows(**tables):
    return {name: rows for name, rows in tables.items()}


class StatMapTests(unittest.TestCase):
    def test_the_data_file_loads_and_every_formula_parses(self):
        stat_map = HP.StatMap.load()
        self.assertIsNotNone(stat_map)
        self.assertEqual(len(stat_map.stats), 269)
        self.assertTrue(stat_map.tables() <= set(HP.SAVE_TABLES), stat_map.tables() - set(HP.SAVE_TABLES))

    def test_no_formula_mixes_career_and_season_tables_and_the_scope_matches_its_tables(self):
        with open(HP.STAT_MAP_FILE, encoding="utf-8") as f:
            raw = json.load(f)["stats"]
        for sid, info in raw.items():
            tables = {t for t, _c in re.findall(r"\b([A-Z0-9]{4})\.(\w{4})\b", info["expr"])}
            if info["expr"] == "passer_rating":
                self.assertEqual(info["scope"], "season" if sid == "7" else "career")
                continue
            self.assertTrue(tables, sid)
            kind = {"career" if t in HP.CAREER_TABLES else "season" for t in tables}
            self.assertEqual(kind, {info["scope"]}, (sid, info))

    def test_the_data_file_holds_no_decompiler_variable_names(self):
        with open(HP.STAT_MAP_FILE, encoding="utf-8") as f:
            text = f.read()
        self.assertIsNone(re.search(r"\b[a-z]Var\d+\b", text))

    def test_a_formula_may_only_use_columns_numbers_plus_times_and_divide(self):
        for bad in ("__import__('os')", "PCOF.caat ** 2", "PCOF.caat - 1", "abs(PCOF.caat)", "PCOF.caat.real", "[1]", "PCOF.caat if 1 else 2", "1.5"):
            with self.assertRaises((ValueError, SyntaxError), msg=bad):
                HP._compile(bad)

    def test_division_is_whole_number_and_a_zero_divisor_makes_the_value_zero(self):
        run, columns = HP._compile("(PCOF.cacm * 100) / PCOF.caat")
        names = {col: name for name, col in columns.items()}
        self.assertEqual(run({names[("PCOF", "cacm")]: 7, names[("PCOF", "caat")]: 12}), 58)
        with self.assertRaises(ZeroDivisionError):
            run({names[("PCOF", "cacm")]: 7, names[("PCOF", "caat")]: 0})


class GradeTests(unittest.TestCase):
    def test_a_statistics_grade_is_zero_a_hundred_or_its_percentage_of_the_reference(self):
        self.assertEqual(HP.stat_grade(0, 50, 0), 0)
        self.assertEqual(HP.stat_grade(-3, 50, 0), 0)
        self.assertEqual(HP.stat_grade(50, 50, 0), 100)
        self.assertEqual(HP.stat_grade(80, 50, 0), 100)
        self.assertEqual(HP.stat_grade(25, 50, 0), 50)
        self.assertEqual(HP.stat_grade(33, 100, 0), 33)

    def test_the_presets_maximum_lowers_the_reference_only_when_it_is_smaller(self):
        self.assertEqual(HP.stat_grade(10, 100, 20), 50)
        self.assertEqual(HP.stat_grade(10, 100, 500), 10)
        self.assertEqual(HP.stat_grade(10, 100, 0), 10)

    def test_a_league_best_of_zero_gives_a_hundred_to_anyone_with_a_positive_value(self):
        self.assertEqual(HP.stat_grade(1, 0, 0), 100)
        self.assertEqual(HP.stat_grade(0, 0, 0), 0)

    def test_production_is_the_weighted_whole_number_average(self):
        self.assertEqual(HP.production_from_grades([(100, 3), (50, 1)]), 87)
        self.assertEqual(HP.production_from_grades([(0, 5), (0, 5)]), 0)
        self.assertEqual(HP.production_from_grades([(70, 1)]), 70)         # a total weight of 1 is the sum itself
        self.assertEqual(HP.production_from_grades([]), 0)

    def test_the_passer_rating(self):
        self.assertEqual(HP.passer_rating(0, 0, 0, 0, 0), 0)
        self.assertEqual(HP.passer_rating(100, 100, 1250, 20, 0), 158)       # the best possible
        self.assertEqual(HP.passer_rating(100, 0, 0, 0, 100), 0)             # the worst possible


class DataTests(unittest.TestCase):
    STATS = HP.StatMap({"stats": {
        "0": {"scope": "career", "expr": "passer_rating"},
        "1": {"scope": "career", "expr": "PCOF.caya"},
        "2": {"scope": "season", "expr": "PSOF.suya / PSNG.sgmp"},
    }})

    def data(self, seyr="0", sewn="0", sest="15", **extra):
        tables = {
            "SEAI": [{"SEYR": seyr, "SEWN": sewn, "SEST": sest}],
            "PGST": [{"PDGS": "1", "PGBS": "1000"}, {"PDGS": "2", "PGBS": "50"}, {"PDGS": "0", "PGBS": "100"}],
            "PCNG": [{"PGID": "7", "cgmp": "16"}, {"PGID": "8", "cgmp": "0"}],
            "PSNG": [{"PGID": "7", "SEYR": "255", "sgmp": "4"}, {"PGID": "7", "SEYR": "3", "sgmp": "1"}],
            "PCOF": [{"PGID": "7", "caya": "500", "caat": "100", "cacm": "70", "cain": "2", "catd": "5"}, {"PGID": "8", "caya": "900"}],
            "PSOF": [{"PGID": "7", "SEYR": "255", "suya": "100"}, {"PGID": "7", "SEYR": "3", "suya": "10"}],
        }
        tables.update(extra)
        return HP.ProductionData(tables, self.STATS)

    def test_the_season_is_the_last_completed_one_until_a_regular_season_week_is_played(self):
        self.assertEqual(self.data("0").season, 255)
        self.assertEqual(self.data("1").season, 0)
        self.assertEqual(self.data("5").season, 4)

    def test_the_season_is_the_current_one_once_a_regular_season_week_has_been_played(self):
        # read off the game: at the end of the first regular season (SEST 0, SEWN 16, SEYR 0) the Production grades follow season 0, not 255
        self.assertEqual(self.data("0", "1", "0").season, 0)
        self.assertEqual(self.data("0", "16", "0").season, 0)
        self.assertEqual(self.data("3", "9", "0").season, 3)
        self.assertEqual(self.data("0", "0", "0").season, 255)       # the first regular-season week not yet played (the preseason's statistics do not count)
        self.assertEqual(self.data("1", "0", "15").season, 0)        # the new league year: the season just finished is the last completed one

    def test_the_offseason_week_counter_does_not_make_it_the_current_season(self):
        self.assertEqual(self.data("0", "10", "15").season, 255)     # draft day: SEWN is 10 there, SEST 15
        self.assertEqual(self.data("0", "23", "15").season, 255)
        self.assertEqual(self.data("0", "0", "9").season, 255)       # the preseason

    def test_a_save_without_the_weeks_played_still_reads_the_last_completed_season(self):
        d = HP.ProductionData({"SEAI": [{"SEYR": "2"}], "PGST": [{"PDGS": "1", "PGBS": "1"}]}, self.STATS)
        self.assertEqual(d.season, 1)

    def test_a_player_with_no_games_has_value_zero_whatever_the_table_holds(self):
        d = self.data()
        self.assertEqual(d.value(1, "8"), 0)
        self.assertEqual(d.value(1, "7"), 500)

    def test_a_season_statistic_reads_the_row_of_the_completed_season_only(self):
        d = self.data("0")                     # season 255: 4 games, 100 yards -> 100 // 4
        self.assertEqual(d.value(2, "7"), 25)
        d = self.data("4")                     # season 3: 1 game, 10 yards
        self.assertEqual(d.value(2, "7"), 10)

    def test_a_zero_divisor_or_a_missing_row_is_zero(self):
        d = self.data(PSNG=[{"PGID": "7", "SEYR": "255", "sgmp": "0"}])
        self.assertEqual(d.value(2, "7"), 0)
        self.assertEqual(self.data().value(1, "99"), 0)

    def test_the_grade_of_a_player_is_built_from_the_presets_statistics(self):
        d = self.data()
        # statistic 1: 500 of 1000 -> 50; statistic 2: 25 of 50 -> 50
        self.assertEqual(d.grade("7", [(1, 2, 0), (2, 2, 0)]), 50)
        self.assertEqual(d.grade("7", [(1, 3, 0)]), 50)
        self.assertEqual(d.grade("8", [(1, 3, 0)]), 0)
        self.assertIsNone(d.grade("7", []))

    def test_a_save_without_league_statistics_is_not_available(self):
        d = HP.ProductionData({"SEAI": [{"SEYR": "0"}]}, self.STATS)
        self.assertFalse(d.available)
        self.assertIsNone(d.grade("7", [(1, 1, 0)]))
        self.assertFalse(HP.ProductionData({}, self.STATS).available)
        self.assertFalse(HP.ProductionData({"PGST": [{"PDGS": "1", "PGBS": "5"}]}, self.STATS).available)       # no season to read

    def test_a_save_with_no_statistics_yet_still_gives_zero_to_everyone(self):
        d = HP.ProductionData({"SEAI": [{"SEYR": "0"}], "PGST": [{"PDGS": "1", "PGBS": "1"}]}, self.STATS)
        self.assertTrue(d.available)
        self.assertEqual(d.grade("7", [(1, 3, 0)]), 0)


class EstimateTests(unittest.TestCase):
    MODEL = {"athletic": {"PSPD": 10.0}, "skill": {"PAWR": 10.0}, "size": (0.0, 0.0),
             "factors": {"OPDW": 20.0, "OINW": 10.0, "OLNW": 10.0, "ODRW": 0.0, "OATW": 10.0, "OPTW": 10.0, "OSZW": 0.0}}

    def row(self):
        r = {"PSPD": "80", "PAWR": "70", "PLRN": "60"}
        for key, col in g.PLAYER_MAX_HARDCODED.items():
            r.setdefault(col, r.get(key, "0"))
        return r

    def test_without_a_production_grade_it_counts_as_zero_as_before(self):
        a = g.philosophy_grades(self.row(), self.MODEL)
        b = g.philosophy_grades(self.row(), self.MODEL, production=0)
        self.assertEqual(a["overall"], b["overall"])
        self.assertIsNone(a["production"])
        self.assertEqual(b["production"], 0)

    def test_a_production_grade_raises_the_overall_by_its_weight_and_leaves_potential_alone(self):
        low = g.philosophy_grades(self.row(), self.MODEL, production=0)
        high = g.philosophy_grades(self.row(), self.MODEL, production=100)
        self.assertGreater(high["overall"], low["overall"])
        self.assertEqual(high["potential"], low["potential"])
        self.assertEqual(high["production"], 100)

    def test_the_overall_is_the_weighted_average_of_all_seven_grades(self):
        got = g.philosophy_grades(self.row(), self.MODEL, production=40)
        f = self.MODEL["factors"]
        parts = [(f["OATW"], got["athletic"]), (f["OINW"], got["intangibles"]), (f["OLNW"], got["learning"]), (f["OPTW"], got["potential"]), (f["OPDW"], 40)]
        want = int(sum(w * v for w, v in parts) / sum(w for w, _v in parts))
        self.assertEqual(got["overall"], want)


class CareerPhaseTests(EstimateTests):
    """A player past his development (PCPH 1 or 2) shows his own overall as his potential (read off the game's Evaluate Roster screen)."""

    def row_with(self, phase):
        r = self.row()
        r[g.PLAYER_MAX_HARDCODED["PSPD"]] = "99"                  # room to grow: his maximum speed is above his speed now
        r["PCPH"] = str(phase)
        return r

    def test_a_developing_player_keeps_the_potential_built_from_his_maximum_ratings(self):
        grown = g.philosophy_grades(self.row_with(0), self.MODEL, production=40)
        flat = g.philosophy_grades(self.row(), self.MODEL, production=40)
        self.assertGreater(grown["potential"], flat["potential"])

    def test_a_player_past_development_has_the_average_of_his_other_grades_as_potential(self):
        got = g.philosophy_grades(self.row_with(1), self.MODEL, production=40)
        f = self.MODEL["factors"]
        parts = [(f["OATW"], got["athletic"]), (f["OINW"], got["intangibles"]), (f["OLNW"], got["learning"]), (f["OPDW"], 40)]
        self.assertEqual(got["potential"], int(sum(w * v for w, v in parts) / sum(w for w, _v in parts)))
        self.assertEqual(g.philosophy_grades(self.row_with(2), self.MODEL, production=40)["potential"], got["potential"])

    def test_room_to_grow_makes_no_difference_to_a_player_past_development(self):
        grown = g.philosophy_grades(self.row_with(2), self.MODEL, production=40)
        flat = self.row()
        flat["PCPH"] = "2"
        self.assertEqual(grown["overall"], g.philosophy_grades(flat, self.MODEL, production=40)["overall"])

    def test_a_save_without_the_phase_column_reads_every_player_as_developing(self):
        r = self.row_with(0)
        del r["PCPH"]
        self.assertEqual(g.philosophy_grades(r, self.MODEL, production=40)["potential"], g.philosophy_grades(self.row_with(0), self.MODEL, production=40)["potential"])


class PresetRowsTests(unittest.TestCase):
    def setUp(self):
        self.saved = (dict(g.PHILOSOPHY_PRODUCTION), dict(g.PHILOSOPHY_CUSTOM))
        g.PHILOSOPHY_PRODUCTION.clear()
        g.PHILOSOPHY_PRODUCTION.update({45: [(1, 2, 0)], 47: [(5, 4, 9)]})
        g.PHILOSOPHY_CUSTOM.clear()
        g.PHILOSOPHY_CUSTOM.update({1000: {"name": "mine", "field": "DTPP", "base": 47, "weights": {}}, 1001: {"name": "none", "field": "DTPP", "base": None, "weights": {}}})

    def tearDown(self):
        g.PHILOSOPHY_PRODUCTION.clear()
        g.PHILOSOPHY_PRODUCTION.update(self.saved[0])
        g.PHILOSOPHY_CUSTOM.clear()
        g.PHILOSOPHY_CUSTOM.update(self.saved[1])

    def test_a_game_preset_uses_its_own_rows(self):
        self.assertEqual(g.philosophy_production_rows(47), [(5, 4, 9)])

    def test_a_saved_preset_uses_the_rows_of_the_preset_it_started_from_or_the_balanced_one(self):
        self.assertEqual(g.philosophy_production_rows(1000), [(5, 4, 9)])
        self.assertEqual(g.philosophy_production_rows(1001), [(1, 2, 0)])           # DT Balanced is 45

    def test_an_unknown_preset_has_none(self):
        self.assertEqual(g.philosophy_production_rows(999), [])


class AccuracyTextTests(unittest.TestCase):
    def test_the_figures_are_consistent_and_the_text_is_built_from_them(self):
        a = g.EST_OVR_ACCURACY
        self.assertLessEqual(a["exact"], a["within_1"])
        self.assertLessEqual(a["within_1"], a["readings"])
        text = g.accuracy_text()
        for part in (str(a["readings"]), f"{100 * a['exact'] / a['readings']:.0f}%", f"{100 * a['within_1'] / a['readings']:.0f}%", str(a["max_off"]), str(a["mean_miss"])):
            self.assertIn(part, text)


if __name__ == "__main__":
    unittest.main()
