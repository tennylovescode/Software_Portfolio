# Serverless REST API

A task-management REST API built around AWS Lambda, API Gateway and DynamoDB. It uses environment-based configuration, input validation, structured JSON logging and consistent HTTP error responses.

## Endpoints
- `GET /tasks/{taskId}` — retrieve a task
- `PUT /tasks/{taskId}` — create or replace a task
- `DELETE /tasks/{taskId}` — delete a task

## Deploy with AWS SAM
1. Install and configure the AWS CLI and AWS SAM CLI.
2. From this directory run `sam build`.
3. Run `sam deploy --guided` and follow the prompts.
4. Use the API URL output from the deployment.

The template creates a DynamoDB table and an API Gateway HTTP API. Review IAM permissions, authentication, throttling, costs and data retention before production use.

## Local checks
```bash
python -m unittest discover -s tests -v
```
