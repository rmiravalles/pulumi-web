"""Azure Functions entry points for anonymous feedback submission and processing."""

import json
import logging
import os
from functools import lru_cache

import azure.functions as func
from azure.core.exceptions import AzureError
from azure.data.tables import TableClient
from azure.identity import DefaultAzureCredential
from azure.storage.queue import QueueClient, TextBase64EncodePolicy

from feedback import normalize_submission, to_table_entity

app = func.FunctionApp()
MAX_REQUEST_BYTES = 8192
FEEDBACK_QUEUE_NAME = "feedback"
FEEDBACK_TABLE_NAME = "Feedback"


@lru_cache(maxsize=1)
def _credential() -> DefaultAzureCredential:
    return DefaultAzureCredential()


@lru_cache(maxsize=1)
def _queue_client() -> QueueClient:
    return QueueClient(
        account_url=os.environ["QUEUE_SERVICE_URI"],
        queue_name=FEEDBACK_QUEUE_NAME,
        credential=_credential(),
        message_encode_policy=TextBase64EncodePolicy(),
    )


@lru_cache(maxsize=1)
def _table_client() -> TableClient:
    return TableClient(
        endpoint=os.environ["FEEDBACK_TABLE_SERVICE_URI"],
        table_name=FEEDBACK_TABLE_NAME,
        credential=_credential(),
    )


@app.route(
    route="feedback",
    methods=["POST", "OPTIONS"],
    auth_level=func.AuthLevel.ANONYMOUS,
)
def submit_feedback(request: func.HttpRequest) -> func.HttpResponse:
    body = request.get_body()
    if len(body) > MAX_REQUEST_BYTES:
        return func.HttpResponse("Request is too large.", status_code=413)

    try:
        payload = json.loads(body)
        submission = normalize_submission(payload)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return func.HttpResponse("Invalid feedback submission.", status_code=400)

    try:
        _queue_client().send_message(json.dumps(submission, ensure_ascii=False))
    except AzureError:
        logging.exception("Could not enqueue feedback.")
        return func.HttpResponse("Feedback could not be accepted. Try again later.", status_code=503)

    logging.info("Feedback accepted; id=%s", submission["id"])
    return func.HttpResponse("Feedback accepted.", status_code=202)


@app.queue_trigger(
    arg_name="message",
    queue_name=FEEDBACK_QUEUE_NAME,
    connection="QueueConnection",
)
def process_feedback(message: func.QueueMessage) -> None:
    try:
        submission = json.loads(message.get_body())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Queue message is not valid JSON.") from error

    entity = to_table_entity(submission)
    _table_client().upsert_entity(entity=entity)
    logging.info("Stored feedback; id=%s", entity["RowKey"])
