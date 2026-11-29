import json
import logging
import os

import azure.functions as func
from azure.core.exceptions import AzureError
from azure.identity import DefaultAzureCredential
from azure.storage.queue import QueueClient, TextBase64EncodePolicy

from feedback import normalize_submission

MAX_REQUEST_BYTES = 8192
FEEDBACK_QUEUE_NAME = "feedback"


def main(req: func.HttpRequest) -> func.HttpResponse:
    body = req.get_body()
    if len(body) > MAX_REQUEST_BYTES:
        return func.HttpResponse("Request is too large.", status_code=413)

    try:
        payload = json.loads(body)
        submission = normalize_submission(payload)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return func.HttpResponse("Invalid feedback submission.", status_code=400)

    try:
        credential = DefaultAzureCredential()
        queue_client = QueueClient(
            account_url=os.environ["QUEUE_SERVICE_URI"],
            queue_name=FEEDBACK_QUEUE_NAME,
            credential=credential,
            message_encode_policy=TextBase64EncodePolicy(),
        )
        queue_client.send_message(json.dumps(submission, ensure_ascii=False))
    except AzureError:
        logging.exception("Could not enqueue feedback.")
        return func.HttpResponse("Feedback could not be accepted. Try again later.", status_code=503)

    logging.info("Feedback accepted; id=%s", submission["id"])
    return func.HttpResponse("Feedback accepted.", status_code=202)
