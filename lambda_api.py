import json
import boto3
import os
import uuid

s3 = boto3.client("s3")

BUCKET_NAME = "image-upload-input-joshads"

def lambda_handler(event, context):
    try:
        body = json.loads(event["body"])

        file_name = body["fileName"]
        file_type = body["fileType"]

        key = f"uploads/{uuid.uuid4()}-{file_name}"

        upload_url = s3.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": key,
                "ContentType": file_type
            },
            ExpiresIn=300
        )

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Allow-Methods": "POST,OPTIONS"
            },
            "body": json.dumps({
                "uploadUrl": upload_url,
                "key": key
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "error": str(e)
            })
        }