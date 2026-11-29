import unittest

import hc09_injuries as inj


def player(pgid, pire="0", pwin="0", **health):
    p = {"PGID": str(pgid), "PFNA": "A", "PLNA": f"P{pgid}", "PPOS": "3", "PIRE": pire, "PWIN": pwin, "PHDC": "900", "PHDX": "900", "PLAC": "950", "PLAX": "950"}
    p.update(health)
    return p


class InjuryTests(unittest.TestCase):
    def setUp(self):
        self.play = [player(1, pire="7", pwin="3", PLAC="400"), player(2), player(3, pire="7"), player(4, pwin="2")]
        self.injy = [{"PGID": "1", "TGID": "5", "INJT": "31", "INJL": "4", "INIR": "0"}]
        self.names = inj.injury_names([{"ENUV": "31", "ENDN": "Broken Wrist"}, {"ENUV": "", "ENDN": "x"}])

    def test_the_injured_are_listed_with_the_games_name_and_the_length(self):
        got = inj.injured(self.injy, self.play, self.names)
        self.assertEqual([(g["name"], g["injury"], g["length"], g["weeks"], g["ir"]) for g in got], [("A P1", "Broken Wrist", 4, 3, False)])
        self.assertEqual(inj.injured([{"PGID": "99", "INJT": "1"}], self.play), [])

    def test_leftover_marks_are_players_marked_hurt_without_an_injury(self):
        self.assertEqual([p["PGID"] for p in inj.leftovers(self.injy, self.play)], ["3", "4"])

    def test_healing_takes_the_row_out_clears_the_marks_and_restores_health_without_touching_the_input(self):
        injy, play, healed = inj.heal(self.injy, self.play, ["1"])
        self.assertEqual((injy, healed), ([], 1))
        self.assertEqual((play[0]["PIRE"], play[0]["PWIN"], play[0]["PLAC"]), ("0", "0", "950"))
        self.assertEqual((self.play[0]["PIRE"], self.play[0]["PLAC"], len(self.injy)), ("7", "400", 1))
        self.assertEqual(play[1], self.play[1])

    def test_clearing_leftovers_leaves_health_and_the_injured_alone(self):
        play, cleared = inj.clear_leftovers(self.injy, self.play)
        self.assertEqual(cleared, 2)
        self.assertEqual((play[2]["PIRE"], play[3]["PWIN"], play[0]["PIRE"]), ("0", "0", "7"))

    def test_setting_the_length(self):
        injy, n = inj.set_length(self.injy, ["1"], 1)
        self.assertEqual((n, injy[0]["INJL"], self.injy[0]["INJL"]), (1, "1", "4"))
        with self.assertRaises(ValueError):
            inj.set_length(self.injy, ["1"], 0)


if __name__ == "__main__":
    unittest.main()
