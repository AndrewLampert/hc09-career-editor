import unittest

import guiHC09


class RookieGradeNoteTests(unittest.TestCase):
    def test_a_first_year_player_with_a_stored_grade_gets_the_note(self):
        self.assertTrue(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0"}, {"27001"}))
        self.assertTrue(guiHC09.shows_stored_grade({"PGID": " 27001 ", "PYRP": " 0 "}, {"27001"}))

    def test_no_note_for_an_older_player_even_with_a_grade_row(self):
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "1"}, {"27001"}))

    def test_no_note_once_the_grade_row_is_gone(self):
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0"}, set()))
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001", "PYRP": "0"}, {"5"}))

    def test_a_row_without_the_columns_is_not_a_rookie(self):
        self.assertFalse(guiHC09.shows_stored_grade({}, {""}))
        self.assertFalse(guiHC09.shows_stored_grade({"PGID": "27001"}, {"27001"}))

    def test_a_save_never_writes_the_grade_table(self):
        self.assertNotIn("RPGR", [code for code, *_ in guiHC09.DB_TABLE_ATTRS])
        self.assertNotIn("RPGR", guiHC09.DB_TABLE_FILES)


if __name__ == "__main__":
    unittest.main()
