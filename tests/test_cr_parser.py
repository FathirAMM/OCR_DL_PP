import unittest

from cr_parser import LABELS, extract_details, extract_key_value, partial_ratio


def line(text, y, x=10):
    return ([[x, y], [x + 100, y], [x + 100, y + 10], [x, y + 10]], (text, 0.99))


PAGE = [
    line("Registration No.", 0),
    line("CAB-1234", 30),
    line("Engine No", 100),
    line("2NZ-998877", 130),
    line("Absolute Owner", 200),
    line("ABC Leasing PLC", 230),
    line("No 1, Main Street", 260),
]


class ParserTests(unittest.TestCase):
    def test_next_line_value(self):
        self.assertEqual(extract_key_value(PAGE, "Registration No.", "next_line", 0, threshold=10), "CAB-1234")
        self.assertEqual(extract_key_value(PAGE, "Engine No", "next_line", 0), "2NZ-998877")

    def test_same_line(self):
        page = [line("Make", 0), line("TOYOTA", 2, x=200), line("Model", 50)]
        self.assertEqual(extract_key_value(page, "Make", "same_line", 1), "TOYOTA")

    def test_list_skips_missing_positions(self):
        # the old code put None in the list, and '\n'.join() then crashed
        self.assertEqual(extract_key_value(PAGE, "Absolute Owner", "next_line", [0, 1, 2]),
                         ["ABC Leasing PLC", "No 1, Main Street"])

    def test_missing_label(self):
        self.assertIsNone(extract_key_value(PAGE, "Wheel Base", "next_line", 0))
        self.assertEqual(extract_key_value(PAGE, "Current Owner/Address/ID.No.", "next_line", [0, 1]), [])

    def test_extract_details_never_crashes(self):
        d = extract_details(PAGE)
        self.assertEqual(set(d), set(LABELS))
        self.assertEqual(d["Absolute Owner"], "ABC Leasing PLC\nNo 1, Main Street")
        self.assertEqual(extract_details(None)["Make"], "")

    def test_partial_ratio(self):
        self.assertGreaterEqual(partial_ratio("EngineNo", "Engine No:"), 80)
        self.assertLess(partial_ratio("EngineNo", "Type of Body"), 60)


if __name__ == "__main__":
    unittest.main()
