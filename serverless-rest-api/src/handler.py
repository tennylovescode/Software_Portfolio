import json
import logging
import os
import re
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)
TABLE_NAME = os.environ.get("TABLE_NAME", "Tasks")
dynamodb = boto3.resource("dynamodb")


def response(status, body):
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body),
    }


def lambda_handler(event, context):
    task_id = (event.get("pathParameters") or {}).get("taskId", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", task_id):
        return response(400, {"error": "taskId must be 1-64 letters, numbers, _ or -"})
    method = event.get("requestContext", {}).get("http", {}).get("method", "")
    table = dynamodb.Table(TABLE_NAME)
    logger.info(json.dumps({"event": "request", "method": method, "task_id": task_id}))

    try:
        if method == "GET":
            item = table.get_item(Key={"taskId": task_id}).get("Item")
            return response(200, item) if item else response(404, {"error": "Task not found"})
        if method == "PUT":
            try:
                payload = json.loads(event.get("body") or "{}")
            except json.JSONDecodeError:
                return response(400, {"error": "Request body must be valid JSON"})
            title = payload.get("title")
            if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
                return response(400, {"error": "title must contain 1-120 characters"})
            item = {
                "taskId": task_id,
                "title": title.strip(),
                "updatedAt": datetime.now(timezone.utc).isoformat(),
            }
            table.put_item(Item=item)
            return response(200, item)
        if method == "DELETE":
            table.delete_item(Key={"taskId": task_id})
            return response(204, {})
        return response(405, {"error": "Method not allowed"})
    except ClientError:
        logger.exception("DynamoDB operation failed")
        return response(500, {"error": "Internal server error"})
