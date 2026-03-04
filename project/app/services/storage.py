import boto3
import uuid
from app.core.config import settings

s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    region_name=settings.aws_region,
)


def upload_to_s3(file_bytes: bytes, filename: str) -> str:
    """Upload file to S3 and return the S3 key."""
    key = f"documents/{uuid.uuid4()}/{filename}"
    s3_client.put_object(
        Bucket=settings.aws_s3_bucket,
        Key=key,
        Body=file_bytes,
        ContentType="application/pdf",
    )
    return key


def download_from_s3(s3_key: str) -> bytes:
    """Download a file from S3 by key."""
    response = s3_client.get_object(Bucket=settings.aws_s3_bucket, Key=s3_key)
    return response["Body"].read()
