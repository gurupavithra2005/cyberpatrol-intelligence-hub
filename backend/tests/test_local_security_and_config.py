import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.models import AuditLog  # noqa: E402
from app.services import config_store, evidence  # noqa: E402
from app.utils.security import create_access_token, decode_access_token, hash_password, verify_password  # noqa: E402


class PasswordTests(unittest.TestCase):
    def test_password_hash_is_not_the_password_and_can_be_verified(self):
        encoded = hash_password("example-passphrase")
        self.assertNotEqual(encoded, "example-passphrase")
        self.assertTrue(verify_password("example-passphrase", encoded))
        self.assertFalse(verify_password("not-the-password", encoded))

    def test_signed_access_token_round_trips_user_identity(self):
        token, expires_in = create_access_token(42, "analyst")
        self.assertGreater(expires_in, 0)
        self.assertEqual(decode_access_token(token), {"sub": "42", "role": "analyst", "exp": unittest.mock.ANY})


class ConfigurationTests(unittest.TestCase):
    def test_all_requested_categories_and_payment_flags_are_configured(self):
        root = BACKEND_DIR.parent / "config"
        fraud = json.loads((root / "fraud_categories.json").read_text(encoding="utf-8"))
        payments = json.loads((root / "payment_indicators.json").read_text(encoding="utf-8"))
        self.assertEqual(len(fraud["categories"]), 21)
        self.assertEqual(len(payments["red_flags"]), 16)
        self.assertIn("QR code", payments["channels"])

    def test_config_appends_a_unique_id_and_refuses_duplicate(self):
        with TemporaryDirectory() as folder:
            folder_path = Path(folder)
            file_path = folder_path / "fraud_categories.json"
            file_path.write_text('{"version":1,"categories":[{"id":"existing","name":"Existing"}]}', encoding="utf-8")
            with patch.object(config_store, "CONFIG_DIR", folder_path):
                config_store.append_config_item("fraud-categories", "categories", {"id": "new-item", "name": "New item"})
                with self.assertRaises(ValueError):
                    config_store.append_config_item("fraud-categories", "categories", {"id": "existing", "name": "Duplicate"})
                self.assertEqual(len(config_store.read_config("fraud-categories")["categories"]), 2)

    def test_invalid_configuration_does_not_replace_the_current_file(self):
        with TemporaryDirectory() as folder:
            folder_path = Path(folder)
            file_path = folder_path / "fraud_categories.json"
            original = '{"version":1,"categories":[{"id":"existing","name":"Existing"}]}\n'
            file_path.write_text(original, encoding="utf-8")
            with patch.object(config_store, "CONFIG_DIR", folder_path):
                with self.assertRaises(ValueError):
                    config_store.write_config("fraud-categories", {"categories": [{"id": "duplicate"}, {"id": "duplicate"}]})
                self.assertEqual(file_path.read_text(encoding="utf-8"), original)


class EvidenceTests(unittest.TestCase):
    def test_evidence_paths_cannot_escape_the_evidence_directory(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            allowed = root / "evidence" / "image.png"
            allowed.parent.mkdir()
            allowed.write_bytes(b"fixture")
            outside = root / "secret.txt"
            outside.write_text("private", encoding="utf-8")
            with patch.object(evidence, "EVIDENCE_DIR", allowed.parent):
                self.assertEqual(evidence.resolve_evidence_file("image.png"), allowed)
                with self.assertRaises(FileNotFoundError):
                    evidence.resolve_evidence_file("../secret.txt")


class AuditLogTests(unittest.TestCase):
    def test_audit_entries_reject_edits_and_deletes(self):
        row = AuditLog(action="test", target_type="test")
        with self.assertRaises(ValueError):
            AuditLog.__mapper__.dispatch.before_update(None, None, row)
        with self.assertRaises(ValueError):
            AuditLog.__mapper__.dispatch.before_delete(None, None, row)


if __name__ == "__main__":
    unittest.main()
