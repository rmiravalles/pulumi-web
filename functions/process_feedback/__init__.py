import json
import logging
import os

import azure.functions as func
from azure.data.tables import TableClient
from azure.identity import DefaultAzureCredential

from feedback import to_table_entity

FEEDBACK_TABLE_NAME = "Feedback"


def main(msg: func.QueueMessage) -> None:
    try:
        submission = json.loads(msg.get_body())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Queue message is not valid JSON.") from error

    entity = to_table_entity(submission)
    table_client = TableClient(
        endpoint=os.environ["FEEDBACK_TABLE_SERVICE_URI"],
        table_name=FEEDBACK_TABLE_NAME,
        credential=DefaultAzureCredential(),
    )
    table_client.upsert_entity(entity=entity)
    logging.info("Stored feedback; id=%s", entity["RowKey"])
