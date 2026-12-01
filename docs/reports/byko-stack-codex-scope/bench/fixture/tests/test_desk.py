import unittest

import display
import partner


class DeskTest(unittest.TestCase):
    def test_known_wait(self):
        row = {"number": "B-9", "wait": 7}
        self.assertEqual(display.ticket(row), "약 7분")
        self.assertEqual(display.board(row), "7분")
        self.assertEqual(partner.encode(row), row)

    def test_absent_wait(self):
        row = {"number": "C-9"}
        self.assertEqual(display.ticket(row), "직원 문의")
        self.assertEqual(display.board(row), "확인 중")
        self.assertEqual(partner.encode(row), {"number": "C-9", "wait": None})
