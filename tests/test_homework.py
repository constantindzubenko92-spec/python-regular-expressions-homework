import unittest

from task_01_validators import validators
from task_02_text_cleaner.main import TEXT, clean_text
from task_03_log_analyzer.main import BASE_DIR, analyze_logs
from task_04_html_parser.main import HTML, analyze_html
from task_05_password_validator.main import validate_password
from task_06_ecommerce_extractor.main import DATA, parse_orders, summarize_orders


class ValidatorTests(unittest.TestCase):
    def assert_cases(self, validator, valid, invalid):
        for expected, cases in ((True, valid), (False, invalid)):
            for value in cases:
                with self.subTest(value=value, expected=expected):
                    self.assertIs(validator(value), expected)

    def test_emails(self):
        self.assert_cases(
            validators.validate_email,
            ("a@b.ua", "test@gmail.com", "first.last@example.co.uk",
             "name+tag@my-domain.net", "TEST_1@EXAMPLE.ORG"),
            ("@example.com", "a@localhost", "a b@example.com",
             "a..b@example.com", "a@-example.com", "a@example.c",
             "a@example.com\n"),
        )

    def test_phones(self):
        self.assert_cases(
            validators.validate_phone,
            ("+380501234567", "380671234567", "0509876543",
             "0931234567", "+380991112233"),
            ("+38050123456", "05098765432", "+48 501234567",
             "050-987-6543", "050９876543", "0509876543\n", ""),
        )

    def test_dates(self):
        self.assert_cases(
            validators.validate_date,
            ("29.02.2024", "29.02.2000", "03.12.2026",
             "01.01.0001", "31.12.9999"),
            ("29.02.2023", "29.02.1900", "31.04.2026",
             "00.01.2026", "01.13.2026", "01.01.0000",
             "1.01.2026", "01/01/2026"),
        )

    def test_usernames(self):
        self.assert_cases(
            validators.validate_username,
            ("Alice", "A1234", "user_name", "z____", "A" + "0" * 19),
            ("user", "A" + "0" * 20, "1Alice", "_Alice", "Аlice",
             "user-name", "user name", "Alice\n"),
        )

    def test_ipv4_addresses(self):
        self.assert_cases(
            validators.validate_ip,
            ("192.168.1.10", "0.0.0.0", "255.255.255.255",
             "127.0.0.1", "10.0.0.5"),
            ("256.1.2.3", "1.2.3", "1.2.3.4.5", "1.2.3.-1",
             "01.2.3.4", "::1", "１.2.3.4", "1.2.3.4 "),
        )

    def test_passwords(self):
        self.assert_cases(
            validate_password,
            ("Python1!", "A1!bcdef", "Aa1!" + "x" * 60, "Aa1% zzz",
             "Aa1*zzzz"),
            ("Aa1!xxx", "Aa1!" + "x" * 61, "python1!", "PYTHON1!",
             "Python!!", "Python12", "Python1?", ""),
        )


class ProcessingTests(unittest.TestCase):
    def test_clean_text(self):
        text, emails, numbers = clean_text(TEXT)
        self.assertEqual(emails, ["test@gmail.com", "admin@example.com"])
        self.assertEqual(numbers, ["1000", "25"])
        self.assertEqual(
            text,
            "Hello World!\nPython is awesome.\nContact: [EMAIL HIDDEN]\n"
            "Another email: [EMAIL HIDDEN]\nPrice: 1000 UAH\nDiscount: 25%",
        )
        self.assertEqual(clean_text("\r\n\t   \n"), ("", [], []))
        self.assertEqual(
            clean_text("Contact:\tmail@example.com.\r\n\rNext!!")[0],
            "Contact: [EMAIL HIDDEN].\nNext!",
        )

    def test_log_analysis(self):
        text = (BASE_DIR / "application.log").read_text(encoding="utf-8")
        report = analyze_logs(text, "2026-12-03")
        self.assertEqual(len(report["entries"]), 7)
        self.assertEqual(report, analyze_logs(text.replace("\n", "\r\n"), "2026-12-03"))
        self.assertEqual(report["entries_for_date"], report["entries"])
        self.assertEqual(report["ip_addresses"], ["192.168.1.10", "10.0.0.5"])
        self.assertEqual(
            report["level_counts"],
            {"INFO": 2, "ERROR": 2, "WARNING": 1, "CRITICAL": 1, "DEBUG": 1},
        )
        self.assertEqual(
            [entry["level"] for entry in report["errors_and_critical"]],
            ["ERROR", "CRITICAL", "ERROR"],
        )
        self.assertEqual(analyze_logs(text, "2026-12-04")["entries_for_date"], [])
        extra = "2026-12-04 01:02:03 INFO Network 999.1.2.3, 10.1.2.3."
        self.assertEqual(analyze_logs(extra, "2026-12-04")["ip_addresses"], ["10.1.2.3"])

    def test_html_analysis(self):
        report = analyze_html(HTML)
        self.assertEqual(len(report["tags"]), 16)
        self.assertEqual(report["paragraph_count"], 2)
        self.assertEqual(report["headings"], ["Python Development", "Regular Expressions"])
        self.assertEqual(report["urls"], ["https://python.org", "https://docs.python.org"])
        self.assertEqual(report["tag_counts"], {"html": 1, "body": 1, "h1": 1, "p": 2, "h2": 1, "a": 2})
        self.assertEqual(report["updated_html"].count(">LINK</a>"), 2)
        mixed = analyze_html("""<H2>A <b>heading</b></H2><a title="a > b" href='/a'>Go</a>""")
        self.assertEqual(mixed["headings"], ["A heading"])
        self.assertEqual(mixed["urls"], ["/a"])
        self.assertIn("""title="a > b" href='/a'>LINK</a>""", mixed["updated_html"])

    def test_order_analysis(self):
        orders = parse_orders(DATA)
        self.assertEqual([order["order_id"] for order in orders], [10001, 10002, 10003])
        self.assertEqual(orders[1]["phone"], "0671234567")
        self.assertEqual(orders, parse_orders(DATA.replace("\n", "\r\n")))
        summary = summarize_orders(orders)
        self.assertEqual(summary["order_count"], 3)
        self.assertEqual(summary["most_expensive_order"], orders[0])
        self.assertEqual(summary["average_price_uah"], 21666.67)
        self.assertEqual(summary["total_discount_uah"], 6200)
        self.assertEqual(summary["gmail_customers"], ["John Smith", "Alice Brown"])
        self.assertIsNone(summarize_orders(parse_orders(""))["average_price_uah"])
        with self.assertRaises(ValueError):
            parse_orders(DATA.replace("Discount: 10%", "Discount: 110%"))


if __name__ == "__main__":
    unittest.main()
