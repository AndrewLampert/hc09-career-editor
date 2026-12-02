import unittest

import guiHC09 as g


class DurabilityBlendTests(unittest.TestCase):
    """The Durability grade counts the current body-part health a third and the maximum two thirds (read off the game's Evaluate Roster screen)."""

    def setUp(self):
        self.saved = g.PHILOSOPHY_BODY_WEIGHTS
        g.PHILOSOPHY_BODY_WEIGHTS = {(3, 0): {c: 1.0 for c in g.PHILOSOPHY_BODY_COLS}}

    def tearDown(self):
        g.PHILOSOPHY_BODY_WEIGHTS = self.saved

    def row(self, maximum, current=None, **extra):
        r = {g.PLAYER_POS_CODE: "3", "PHAN": "0"}
        for col, attr in g.PHILOSOPHY_BODY_COLS.items():
            r[attr] = str(maximum)
            if current is not None:
                r[g.PHILOSOPHY_BODY_CURRENT_COLS[col]] = str(current)
        r.update(extra)
        return r

    def test_a_healthy_player_reads_his_maximum(self):
        self.assertEqual(g._durability_grade(self.row(900, 900)), 90)

    def test_a_hurt_player_reads_lower_by_a_third_of_the_missing_health(self):
        self.assertEqual(g._durability_grade(self.row(900, 600)), 80)       # (2 * 900 + 600) / 3 = 800
        self.assertEqual(g._durability_grade(self.row(900, 0)), 60)

    def test_a_save_without_the_current_columns_counts_the_maximum_alone(self):
        self.assertEqual(g._durability_grade(self.row(900)), 90)

    def test_weights_still_apply_per_part(self):
        w = {c: 0.0 for c in g.PHILOSOPHY_BODY_COLS}
        w["HDWC"] = 1.0
        g.PHILOSOPHY_BODY_WEIGHTS = {(3, 0): w}
        r = self.row(900, 900)
        r[g.PHILOSOPHY_BODY_CURRENT_COLS["HDWC"]] = "300"                   # only the head counts: (2 * 900 + 300) / 3 = 700
        self.assertEqual(g._durability_grade(r), 70)

    def test_a_player_with_no_weights_has_no_grade(self):
        r = self.row(900, 900)
        r[g.PLAYER_POS_CODE] = "9"
        self.assertIsNone(g._durability_grade(r))


if __name__ == "__main__":
    unittest.main()
