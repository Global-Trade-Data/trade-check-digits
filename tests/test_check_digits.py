import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import trade_check_digits as t


class Tests(unittest.TestCase):
    def test_container(self):
        self.assertEqual(t.container_check_digit("CSQU305438"), 3)
        self.assertTrue(t.is_valid("container", "CSQU 305438-3"))
        self.assertFalse(t.is_valid("container", "CSQU3054384"))

    def test_letter_values_skip_multiples_of_11(self):
        self.assertEqual([t._LETTERS[c] for c in "ABKLUVZ"], [10, 12, 21, 23, 32, 34, 38])

    def test_awb(self):
        self.assertEqual(t.awb_check_digit("1234567"), 1234567 % 7)
        self.assertTrue(t.is_valid("awb", "020-1234567%d" % (1234567 % 7)))

    def test_gtin(self):
        for good in ("4006381333931", "036000291452", "96385074"):
            self.assertTrue(t.is_valid("gtin", good), good)
        self.assertFalse(t.is_valid("gtin", "4006381333932"))

    def test_every_single_digit_error_in_gtin_is_caught(self):
        good = "4006381333931"
        for i in range(13):
            for d in "0123456789":
                if d != good[i]:
                    self.assertFalse(t.is_valid("gtin", good[:i] + d + good[i + 1:]))

    def test_suggestions(self):
        self.assertIn("CSQU3054383", t.suggest("container", "CSQU3504383"))
        self.assertIn("CSQU3054383", t.suggest("container", "CSQU3O54383"))

    def test_formats(self):
        self.assertEqual(t.check("container", "ABC123")[0], "wrong_format")
        with self.assertRaises(ValueError):
            t.gtin_check_digit("12")


if __name__ == "__main__":
    unittest.main()
