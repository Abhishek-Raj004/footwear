import uuid
from pathlib import Path

import boto3
from botocore.client import Config
from fastapi import UploadFile

from app.core.config import get_settings


class StorageService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = boto3.client(
            "s3",
            endpoint_url=self.settings.s3_endpoint_url,
            aws_access_key_id=self.settings.s3_access_key_id,
            aws_secret_access_key=self.settings.s3_secret_access_key,
            region_name=self.settings.s3_region_name,
            config=Config(signature_version="s3v4"),
        )

    def ensure_bucket(self) -> None:
        buckets = self.client.list_buckets().get("Buckets", [])
        if not any(bucket["Name"] == self.settings.s3_bucket_name for bucket in buckets):
            self.client.create_bucket(Bucket=self.settings.s3_bucket_name)

    def upload_public_file(self, file: UploadFile, folder: str = "products") -> str:
        self.ensure_bucket()
        suffix = Path(file.filename or "image.jpg").suffix or ".jpg"
        key = f"{folder}/{uuid.uuid4()}{suffix}"
        self.client.upload_fileobj(
            file.file,
            self.settings.s3_bucket_name,
            key,
            ExtraArgs={"ContentType": file.content_type or "application/octet-stream"},
        )
        return f"{self.settings.s3_public_url}/{key}"
