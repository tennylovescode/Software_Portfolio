import json
import tempfile
import unittest
from pathlib import Path

from password_manager import PasswordVault, generate_password


class PasswordVaultTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "vault.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_create_add_unlock_and_retrieve(self):
        vault = PasswordVault(self.path)
        vault.create("correct horse battery staple")
        vault.add("Email", "user@example.com", "S3cure!Pass")
        raw = self.path.read_text(encoding="utf-8")
        self.assertNotIn("S3cure!Pass", raw)
        self.assertNotIn("user@example.com", raw)

        reopened = PasswordVault(self.path)
        reopened.unlock("correct horse battery staple")
        self.assertEqual(reopened.get("Email")["password"], "S3cure!Pass")
        self.assertEqual(reopened.list_services(), ["Email"])

    def test_wrong_master_password_is_rejected(self):
        PasswordVault(self.path).create("correct horse battery staple")
        with self.assertRaisesRegex(ValueError, "Incorrect master password"):
            PasswordVault(self.path).unlock("wrong password long enough")

    def test_delete_entry(self):
        vault = PasswordVault(self.path)
        vault.create("correct horse battery staple")
        vault.add("Email", "user@example.com", "secret")
        vault.delete("Email")
        self.assertEqual(vault.list_services(), [])

    def test_password_generator_policy(self):
        password = generate_password(24)
        self.assertEqual(len(password), 24)
        self.assertTrue(any(c.islower() for c in password))
        self.assertTrue(any(c.isupper() for c in password))
        self.assertTrue(any(c.isdigit() for c in password))
        self.assertTrue(any(c in "!@#$%^&*()-_=+" for c in password))


if __name__ == "__main__":
    unittest.main()
