import json
import boto3
import os
from PIL import Image
import io
import urllib.parse

s3 = boto3.client("s3")

INPUT_BUCKET = "image-upload-input-joshads"
OUTPUT_BUCKET = "image-processed-output-joshads"

SIZES = {
    "1080p": 1080,
    "720p": 720,
    "480p": 480
}

def lambda_handler(event, context):
    try:
        # -----------------------------
        # Get S3 object info
        # -----------------------------
        record = event["Records"][0]
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(
            record["s3"]["object"]["key"]
        )

        # -----------------------------
        # Read image from S3
        # -----------------------------
        response = s3.get_object(Bucket=bucket, Key=key)
        image_bytes = response["Body"].read()
        img = Image.open(io.BytesIO(image_bytes))

        filename = os.path.basename(key)

        # -----------------------------
        # Resize and upload
        # -----------------------------
        for label, height in SIZES.items():
            resized = img.copy()
            resized.thumbnail((9999, height))

            if resized.mode in ("RGBA", "P"):
                resized = resized.convert("RGB")

            buffer = io.BytesIO()
            resized.save(buffer, format="JPEG", quality=75)
            buffer.seek(0)

            output_key = f"{label}/{filename}"

            s3.put_object(
                Bucket=OUTPUT_BUCKET,
                Key=output_key,
                Body=buffer.getvalue(),
                ContentType="image/jpeg"
            )

        return {
            "statusCode": 200,
            "body": json.dumps("Image processed successfully")
        }

    except Exception as e:
        print(e)
        return {
            "statusCode": 500,
            "body": json.dumps(str(e))
        }