import boto3
import logging
from typing import Tuple, Optional, List, Dict, Any
from datetime import datetime
from ..config import settings

logger = logging.getLogger(__name__)

s3 = boto3.client(
    "s3",
    endpoint_url=settings.R2_ENDPOINT_URL,
    aws_access_key_id=settings.R2_ACCESS_KEY_ID,
    aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
    region_name="auto",
)


def upload_pdf(
    pdf_bytes: bytes, bucket_prefix: str, file_key: str
) -> Tuple[str, str, str, int]:
    """
    Upload PDF to R2 and return (bucket, key, url, size_bytes)
    """
    bucket = settings.R2_BUCKET_NAME
    object_key = f"{bucket_prefix.rstrip('/')}/{file_key.lstrip('/')}"

    try:
        logger.info(f"Uploading PDF to R2: {bucket}/{object_key}")
        s3.put_object(
            Bucket=bucket, Key=object_key, Body=pdf_bytes, ContentType="application/pdf"
        )

        url = f"{settings.R2_ENDPOINT_URL}/{bucket}/{object_key}"
        size_bytes = len(pdf_bytes)

        logger.info(f"Successfully uploaded PDF: {object_key} ({size_bytes} bytes)")
        return bucket, object_key, url, size_bytes

    except Exception as e:
        logger.error(f"Failed to upload PDF to R2: {e}")
        raise


def list_objects(
    bucket_prefix: str, page_size: int, continuation_token: Optional[str] = None
) -> Dict[str, Any]:
    """
    List objects in R2 with pagination
    """
    bucket = settings.R2_BUCKET_NAME

    try:
        params = {"Bucket": bucket, "Prefix": bucket_prefix, "MaxKeys": page_size}

        if continuation_token:
            params["ContinuationToken"] = continuation_token

        response = s3.list_objects_v2(**params)

        objects = []
        for obj in response.get("Contents", []):
            objects.append(
                {
                    "key": obj["Key"],
                    "size": obj["Size"],
                    "last_modified": obj["LastModified"].isoformat(),
                }
            )

        next_token = response.get("NextContinuationToken")

        return {"prefix": bucket_prefix, "objects": objects, "next_token": next_token}

    except Exception as e:
        logger.error(f"Failed to list objects from R2: {e}")
        raise


def generate_presigned_url(key: str, expires: int = 3600) -> str:
    """Generate presigned URL for an object"""
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.R2_BUCKET_NAME, "Key": key},
        ExpiresIn=expires,
    )
