import unittest

import guiHC09


class StoredGradeTests(unittest.TestCase):
    def test_the_grade_is_read_per_player_and_team(self):
        rows = [{"PGID": "27001", "TGID": "14", "POVG": "76"}, {"PGID": "27001", "TGID": "21", "POVG": "30"}, {"PGID": " 27002 ", "TGID": " 14", "POVG": " 0 "},
                {"PGID": "27003", "TGID": "14", "POVG": ""}, {"PGID": "27004", "TGID": "14", "POVG": "-5"}, {"TGID": "14", "POVG": "50"}, {"PGID": "27005", "POVG": "50"}]
        self.assertEqual(guiHC09.stored_grades_from_rows(rows), {"27001": {"14": 76, "21": 30}, "27002": {"14": 0}})

    def test_a_second_row_for_the_same_player_and_team_is_the_later_one(self):
        rows = [{"PGID": "1", "TGID": "14", "POVG": "50"}, {"PGID": "1", "TGID": "14", "POVG": "52"}]
        self.assertEqual(guiHC09.stored_grades_from_rows(rows), {"1": {"14": 52}})

    def test_a_first_year_player_gets_the_stored_grade_of_his_own_team(self):
        stored = {"27001": {"14": 76, "21": 30}}
        self.assertEqual(guiHC09.stored_grade_of({"PGID": "27001", "PYRP": "0", "TGID": "14"}, stored), 76)
        self.assertEqual(guiHC09.stored_grade_of({"PGID": " 27001 ", "PYRP": " 0 ", "TGID": " 14 "}, stored), 76)
        self.assertEqual(guiHC09.stored_grade_of({"PGID": "27001", "PYRP": "0", "TGID": "21"}, stored), 30)

    def test_no_grade_when_his_team_has_no_row(self):
        self.assertIsNone(guiHC09.stored_grade_of({"PGID": "27001", "PYRP": "0", "TGID": "9"}, {"27001": {"14": 76}}))
        self.assertIsNone(guiHC09.stored_grade_of({"PGID": "27001", "PYRP": "0", "TGID": "14"}, {}))

    def test_no_grade_for_an_older_player_even_with_a_row(self):
        self.assertIsNone(guiHC09.stored_grade_of({"PGID": "27001", "PYRP": "1", "TGID": "14"}, {"27001": {"14": 76}}))

    def test_a_grade_of_zero_is_a_grade(self):
        row, stored = {"PGID": "5", "PYRP": "0", "TGID": "14"}, {"5": {"14": 0}}
        self.assertEqual(guiHC09.stored_grade_of(row, stored), 0)
        self.assertTrue(guiHC09.shows_stored_grade(row, stored))

    def test_the_note_shows_for_a_first_year_player_with_a_grade_only(self):
        stored = {"27001": {"14": 76}}
        self.assertTrue(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0", "TGID": "14"}, stored))
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "1", "TGID": "14"}, stored))
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0", "TGID": "14"}, {}))
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0", "TGID": "9"}, stored))

    def test_a_row_without_the_columns_is_not_a_rookie(self):
        self.assertIsNone(guiHC09.stored_grade_of({"PGID": "27001", "TGID": "14"}, {"27001": {"14": 76}}))      # no years column
        self.assertIsNone(guiHC09.stored_grade_of({}, {"": {"": 5}}))

    def test_the_note_names_the_grade(self):
        self.assertIn("76", guiHC09.ROOKIE_GRADE_NOTE.format(grade=76))

    def test_a_save_never_writes_the_grade_table(self):
        self.assertNotIn("RPGR", [code for code, *_ in guiHC09.DB_TABLE_ATTRS])
        self.assertNotIn("RPGR", guiHC09.DB_TABLE_FILES)


if __name__ == "__main__":
    unittest.main()
