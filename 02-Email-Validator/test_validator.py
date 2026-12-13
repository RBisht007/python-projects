import unittest

from validator import validate_email


class TestEmailValidator(unittest.TestCase):

    def test_valid_emails(self):

        self.assertTrue(validate_email("rahul@gmail.com"))

        self.assertTrue(validate_email("john@yahoo.com"))

    def test_invalid_emails(self):

        self.assertFalse(validate_email("rahulgmail.com"))

        self.assertFalse(validate_email("@gmail.com"))

        self.assertFalse(validate_email("rahul@"))

        self.assertFalse(validate_email("rahul@gmail"))

    def test_spaces(self):

        self.assertTrue(validate_email("  rahul@gmail.com  "))


if __name__ == "__main__":
    unittest.main()