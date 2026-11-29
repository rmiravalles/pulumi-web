import unittest
import uuid
from datetime import datetime

from functions.feedback import normalize_submission, to_table_entity


class FeedbackTests(unittest.TestCase):
    def test_normalizes_submission_and_maps_private_table_entity(self):
        submission = normalize_submission(
            {"message": "  A useful note  ", "email": " reader@example.com "}
        )

        self.assertEqual(submission["message"], "A useful note")
        self.assertEqual(submission["email"], "reader@example.com")
        self.assertTrue(uuid.UUID(submission["id"]))
        self.assertIsNotNone(datetime.fromisoformat(submission["created_at"]))

        entity = to_table_entity(submission)
        self.assertEqual(entity["PartitionKey"], "feedback")
        self.assertEqual(entity["RowKey"], submission["id"])
        self.assertEqual(entity["message"], "A useful note")
        self.assertEqual(entity["email"], "reader@example.com")

    def test_email_is_optional(self):
        submission = normalize_submission({"message": "No reply needed"})

        self.assertNotIn("email", submission)
        self.assertNotIn("email", to_table_entity(submission))

    def test_rejects_invalid_submission_fields(self):
        invalid_payloads = [
            None,
            {"message": ""},
            {"message": "   "},
            {"message": "x" * 4001},
            {"message": "A note", "email": "not-an-email"},
            {"message": "A note", "unexpected": "field"},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(ValueError):
                    normalize_submission(payload)

    def test_rejects_invalid_queued_message(self):
        with self.assertRaisesRegex(ValueError, "metadata"):
            to_table_entity(
                {"id": "not-a-uuid", "message": "A note", "created_at": "not-a-date"}
            )


if __name__ == "__main__":
    unittest.main()
