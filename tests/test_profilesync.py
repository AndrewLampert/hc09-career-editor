import unittest

import hc09_profilesync as PS


def row(bokl, setl="1", plyl="1", **extra):
    r = {"BOKL": str(bokl), "SETL": str(setl), "PLYL": str(plyl), "PLTP": "0"}
    r.update(extra)
    return r


class ReplaceBookRowsTests(unittest.TestCase):
    def keys(self, rows):
        return [(int(r["BOKL"]), int(r["PLYL"])) for r in rows]

    def test_the_new_rows_go_where_the_old_ones_were(self):
        old = [row(252, plyl=1), row(3, plyl=10), row(3, plyl=11), row(5, plyl=20)]
        got = PS.replace_book_rows(old, 3, [row(3, plyl=12), row(3, plyl=13), row(3, plyl=14)])
        self.assertEqual(self.keys(got), [(252, 1), (3, 12), (3, 13), (3, 14), (5, 20)])

    def test_the_old_rows_of_the_book_are_all_dropped_even_when_apart(self):
        old = [row(3, plyl=10), row(5, plyl=20), row(3, plyl=11)]
        got = PS.replace_book_rows(old, 3, [row(3, plyl=99)])
        self.assertEqual(self.keys(got), [(3, 99), (5, 20)])

    def test_other_books_rows_are_the_same_objects_untouched(self):
        other = row(5, plyl=20)
        got = PS.replace_book_rows([row(3, plyl=10), other], 3, [])
        self.assertEqual(got, [other])

    def test_a_book_with_no_rows_goes_among_the_custom_books_in_number_order(self):
        old = [row(252, plyl=1), row(300, plyl=2), row(1, plyl=3), row(2, plyl=4), row(6, plyl=5)]
        got = PS.replace_book_rows(old, 4, [row(4, plyl=40)])
        self.assertEqual(self.keys(got), [(252, 1), (300, 2), (1, 3), (2, 4), (4, 40), (6, 5)])

    def test_a_book_below_every_custom_book_goes_before_them(self):
        old = [row(252, plyl=1), row(3, plyl=3), row(6, plyl=5)]
        self.assertEqual(self.keys(PS.replace_book_rows(old, 1, [row(1, plyl=9)])), [(252, 1), (1, 9), (3, 3), (6, 5)])

    def test_with_no_custom_rows_at_all_it_goes_at_the_end(self):
        old = [row(252, plyl=1), row(300, plyl=2)]
        self.assertEqual(self.keys(PS.replace_book_rows(old, 2, [row(2, plyl=7)])), [(252, 1), (300, 2), (2, 7)])

    def test_the_input_list_is_not_changed(self):
        old = [row(3, plyl=10), row(5, plyl=20)]
        before = [dict(r) for r in old]
        PS.replace_book_rows(old, 3, [row(3, plyl=11)])
        self.assertEqual(old, before)


def plab(bgid, pbgi, name, side="1", parent="427"):
    return {"PI34": "0", "BGID": str(bgid), "BORD": str(bgid), "BOFF": side, "PBGI": str(pbgi), "BNAM": name, "PBAN": "", "PBPR": parent}


PLAB_COLS = ["PI34", "BGID", "BORD", "BOFF", "PBGI", "BNAM", "PBAN", "PBPR"]
LINK_COLS = {"PGPL": ["BOKL", "SETL", "PLYL", "PLTP"], "PGSS": ["BOKL", "SETL"], "PGSL": ["BOKL", "SETL", "PBFM"], "PGFM": ["BOKL", "PBFM", "SRFM"]}


def tables(**kw):
    out = {t: [] for t in PS.TABLES}
    out.update(kw)
    return out


def heads():
    h = {t: [] for t in PS.TABLES}
    h["PLAB"] = PLAB_COLS
    h.update(LINK_COLS)
    return h


class PlanTests(unittest.TestCase):
    def profile(self):
        return tables(PLAB=[plab(46, 1, "Collage"), plab(47, 2, "Other")],
                      PGPL=[row(1, 10, 100), row(1, 10, 101), row(2, 11, 110)],
                      PGSS=[{"BOKL": "1", "SETL": "10"}, {"BOKL": "2", "SETL": "11"}],
                      PGSL=[{"BOKL": "1", "SETL": "10", "PBFM": "5"}, {"BOKL": "2", "SETL": "11", "PBFM": "6"}],
                      PGFM=[{"BOKL": "1", "PBFM": "5", "SRFM": "5"}, {"BOKL": "2", "PBFM": "6", "SRFM": "6"}])

    def career(self):
        return tables(PLAB=[plab(46, 1, "Old name")], PGPL=[row(252, 1, 1), row(1, 10, 100), row(1, 10, 999)], PGSS=[{"BOKL": "252", "SETL": "1"}, {"BOKL": "1", "SETL": "10"}],
                      PGSL=[{"BOKL": "252", "SETL": "1", "PBFM": "9"}], PGFM=[{"BOKL": "252", "PBFM": "9", "SRFM": "9"}])

    def test_the_career_lacking_the_book_gets_its_row_and_links(self):
        c = tables(PGPL=[row(252, 1, 1)])
        r = PS.plan(self.profile(), c, heads(), "1", "46")
        self.assertEqual(r["bokl"], "1")
        self.assertEqual({"PLAB", "PGPL", "PGSS", "PGSL", "PGFM"}, set(r["tables"]))
        self.assertEqual([x["BNAM"] for x in r["tables"]["PLAB"]], ["Collage"])
        self.assertEqual([(x["BOKL"], x["PLYL"]) for x in r["tables"]["PGPL"]], [("252", "1"), ("1", "100"), ("1", "101")])
        self.assertEqual(r["counts"]["PGPL"], (0, 2))

    def test_the_books_links_are_replaced_by_the_profiles_and_other_books_stay(self):
        r = PS.plan(self.profile(), self.career(), heads(), "1", "46")
        self.assertEqual([(x["BOKL"], x["PLYL"]) for x in r["tables"]["PGPL"]], [("252", "1"), ("1", "100"), ("1", "101")])
        self.assertNotIn("PGSS", r["tables"])                                              # the career's PGSS rows of the book are already the profile's: nothing to write
        self.assertEqual([x["BOKL"] for x in r["tables"]["PGSL"]], ["252", "1"])
        self.assertEqual([x["BOKL"] for x in r["tables"]["PGFM"]], ["252", "1"])
        self.assertNotIn("2", [x["BOKL"] for x in r["tables"]["PGPL"]])               # the profile's OTHER custom playbook is not copied

    def test_the_name_of_an_existing_playbook_row_follows_the_profile_and_its_keys_stay(self):
        r = PS.plan(self.profile(), self.career(), heads(), "1", "46")
        row_ = r["tables"]["PLAB"][0]
        self.assertEqual((row_["BNAM"], row_["BGID"], row_["PBGI"]), ("Collage", "46", "1"))

    def test_a_career_that_already_holds_the_playbook_exactly_has_nothing_to_change(self):
        prof = self.profile()
        car = tables(PLAB=[dict(r) for r in prof["PLAB"][:1]], PGPL=[dict(r) for r in prof["PGPL"][:2]], PGSS=[dict(prof["PGSS"][0])], PGSL=[dict(prof["PGSL"][0])], PGFM=[dict(prof["PGFM"][0])])
        r = PS.plan(prof, car, heads(), "1", "46")
        self.assertEqual(r["tables"], {})

    def test_a_playbook_the_profile_does_not_have_is_refused(self):
        with self.assertRaises(ValueError):
            PS.plan(self.profile(), self.career(), heads(), "1", "99")

    def test_the_input_tables_are_not_changed(self):
        prof, car = self.profile(), self.career()
        before = ({t: [dict(r) for r in rows] for t, rows in prof.items()}, {t: [dict(r) for r in rows] for t, rows in car.items()})
        PS.plan(prof, car, heads(), "1", "46")
        self.assertEqual(({t: [dict(r) for r in rows] for t, rows in prof.items()}, {t: [dict(r) for r in rows] for t, rows in car.items()}), before)

    def test_the_summary_says_what_changed(self):
        r = PS.plan(self.profile(), self.career(), heads(), "1", "46")
        self.assertIn("Collage", PS.summary(r))
        self.assertIn("plays 2 -> 2", PS.summary(r))


class SyncedByIdentityTests(unittest.TestCase):
    """Two plays of one playbook with the same name are both brought up to date (Codex, #151: the first one's name used to make the loop skip the second)."""

    def test_two_plays_with_one_name_are_both_synced(self):
        from unittest import mock
        prof = tables(PLAB=[plab(46, 1, "Collage")], PGPL=[row(1, 10, 100), row(1, 11, 101)],
                      PBPL=[{"SETL": "10", "PLYL": "100", "name": "Same Name"}, {"SETL": "11", "PLYL": "101", "name": "Same Name"}])
        car = tables(PLAB=[plab(46, 1, "Collage")], PGPL=[row(1, 10, 100), row(1, 11, 101)],
                     PBPL=[{"SETL": "10", "PLYL": "100", "name": "Same Name"}, {"SETL": "11", "PLYL": "101", "name": "Same Name"}])
        calls = []

        def fake_sync(profile, career, setl, plyl):
            calls.append((setl, plyl))
            return {"PLYS": [{"PSAL": "1", "ARTL": "2", "PLYL": str(plyl), "PLRR": "0", "poso": "0"}]}

        with mock.patch.object(PS.PL, "missing_definitions", lambda *a, **k: ({t: [] for t in PS.PL.DEFINITION_TABLES}, [])), mock.patch.object(PS.PL, "sync_play_definition", fake_sync):
            r = PS.plan(prof, car, heads(), "1", "46")
        self.assertEqual(sorted(calls), [(10, 100), (11, 101)])
        self.assertEqual(r["synced"], ["Same Name", "Same Name"])

    def test_a_play_that_appears_twice_in_the_links_is_synced_once(self):
        from unittest import mock
        prof = tables(PLAB=[plab(46, 1, "Collage")], PGPL=[row(1, 10, 100), row(1, 10, 100)], PBPL=[{"SETL": "10", "PLYL": "100", "name": "A"}])
        car = tables(PLAB=[plab(46, 1, "Collage")], PGPL=[row(1, 10, 100)], PBPL=[{"SETL": "10", "PLYL": "100", "name": "A"}])
        calls = []
        with mock.patch.object(PS.PL, "missing_definitions", lambda *a, **k: ({t: [] for t in PS.PL.DEFINITION_TABLES}, [])),                 mock.patch.object(PS.PL, "sync_play_definition", lambda p, c, setl, plyl: (calls.append((setl, plyl)), {})[1]):
            PS.plan(prof, car, heads(), "1", "46")
        self.assertEqual(calls, [(10, 100)])


if __name__ == "__main__":
    unittest.main()
