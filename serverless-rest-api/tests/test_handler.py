import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import handler


class HandlerTests(unittest.TestCase):
    def event(self, method, task_id="task-1", body=None):
        return {
            "pathParameters": {"taskId": task_id},
            "requestContext": {"http": {"method": method}},
            "body": json.dumps(body) if body is not None else None,
        }

    @patch.object(handler.dynamodb, "Table")
    def test_put_validates_and_saves(self, table):
        result = handler.lambda_handler(self.event("PUT", body={"title": "Write tests"}), None)
        self.assertEqual(result["statusCode"], 200)
        table.return_value.put_item.assert_called_once()

    def test_rejects_invalid_id(self):
        result = handler.lambda_handler(self.event("GET", "../bad"), None)
        self.assertEqual(result["statusCode"], 400)

    @patch.object(handler.dynamodb, "Table")
    def test_missing_item_returns_404(self, table):
        table.return_value.get_item.return_value = {}
        result = handler.lambda_handler(self.event("GET"), None)
        self.assertEqual(result["statusCode"], 404)


if __name__ == "__main__":
    unittest.main()
