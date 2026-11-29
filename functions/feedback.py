"""Validation and storage mapping for feedback submissions."""

import re
import uuid
from datetime import datetime, timezone

MAX_MESSAGE_LENGTH = 4000
MAX_EMAIL_LENGTH = 254
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_submission(payload: object) -> dict[str, str]:
    if not isinstance(payload, dict) or not set(payload).issubset({"message", "email"}):
        raise ValueError("Submission must contain only message and email fields.")

    message = payload.get("message")
    if not isinstance(message, str):
        raise ValueError("Message must be text.")
    message = message.strip()
    if not message or len(message) > MAX_MESSAGE_LENGTH:
        raise ValueError("Message length is invalid.")

    email = payload.get("email", "")
    if not isinstance(email, str):
        raise ValueError("Email must be text.")
    email = email.strip()
    if len(email) > MAX_EMAIL_LENGTH or (email and not EMAIL_PATTERN.fullmatch(email)):
        raise ValueError("Email address is invalid.")

    submission = {
        "id": str(uuid.uuid4()),
        "message": message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    if email:
        submission["email"] = email
    return submission


def to_table_entity(submission: object) -> dict[str, str]:
    if not isinstance(submission, dict):
        raise ValueError("Queued feedback must be an object.")

    identifier = submission.get("id")
    message = submission.get("message")
    created_at = submission.get("created_at")
    if not isinstance(identifier, str) or not isinstance(message, str) or not isinstance(created_at, str):
        raise ValueError("Queued feedback is missing required fields.")
    try:
        uuid.UUID(identifier)
        datetime.fromisoformat(created_at)
    except ValueError as error:
        raise ValueError("Queued feedback has invalid metadata.") from error
    if not message or len(message) > MAX_MESSAGE_LENGTH:
        raise ValueError("Queued feedback has an invalid message.")

    entity = {
        "PartitionKey": "feedback",
        "RowKey": identifier,
        "message": message,
        "created_at": created_at,
    }
    email = submission.get("email")
    if email is not None:
        if not isinstance(email, str) or len(email) > MAX_EMAIL_LENGTH:
            raise ValueError("Queued feedback has an invalid email.")
        if email and not EMAIL_PATTERN.fullmatch(email):
            raise ValueError("Queued feedback has an invalid email.")
        if email:
            entity["email"] = email
    return entity
