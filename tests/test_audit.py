
import unittest

from app.database import setup_database
from task4 import safe_audit_text


class TestAudit(unittest.TestCase):

    def test_database(self):
        setup_database()
        self.assertTrue(True)

    def test_secret_redaction(self):
        result = safe_audit_text(
            "sk-abcdefghijklmnopqrstuvwxyz"
        )

        self.assertIn("[REDACTED_SECRET]", result)

    def test_email_redaction(self):
        result = safe_audit_text(
            "person@example.com"
        )

        self.assertIn("[REDACTED_EMAIL]", result)


if __name__ == "__main__":
    unittest.main()
