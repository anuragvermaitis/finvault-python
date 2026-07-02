from functools import cached_property

import boto3

from app.core.config import get_settings


class S3Storage:
    def __init__(self) -> None:
        self.settings = get_settings()

    @cached_property
    def client(self):
        return boto3.client(
            "s3",
            region_name=self.settings.aws_region,
            aws_access_key_id=self.settings.aws_access_key_id,
            aws_secret_access_key=self.settings.aws_secret_access_key,
        )

    def presigned_upload_url(self, key: str, content_type: str, expires_in: int = 900) -> str:
        if not self.settings.s3_bucket:
            raise RuntimeError("S3_BUCKET is not configured")
        return self.client.generate_presigned_url(
            "put_object",
            Params={"Bucket": self.settings.s3_bucket, "Key": key, "ContentType": content_type},
            ExpiresIn=expires_in,
        )
