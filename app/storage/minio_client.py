import boto3
from botocore.exceptions import ClientError

from app.core.config import settings


def _endpoint_url() -> str:
    if settings.minio_endpoint.startswith(("http://", "https://")):
        return settings.minio_endpoint
    return f"http://{settings.minio_endpoint}"


class MinioClient:
    def __init__(self):
        self._client = boto3.client(
            "s3",
            endpoint_url=_endpoint_url(),
            aws_access_key_id=settings.minio_access_key,
            aws_secret_access_key=settings.minio_secret_key,
        )
        self._known_buckets: set[str] = set()

    def ensure_bucket(self, bucket_name: str) -> None:
        if bucket_name in self._known_buckets:
            return

        try:
            self._client.head_bucket(Bucket=bucket_name)
        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code")
            if error_code not in {"404", "NoSuchBucket", "NotFound"}:
                raise

            self._client.create_bucket(Bucket=bucket_name)

        self._known_buckets.add(bucket_name)

    def put_object(
        self,
        bucket_name: str,
        object_name: str,
        data,
        length: int,
        content_type: str | None,
    ) -> None:
        self.ensure_bucket(bucket_name)

        self._client.put_object(
            Bucket=bucket_name,
            Key=object_name,
            Body=data.read(length),
            ContentType=content_type or "application/octet-stream",
        )

    def get_object(self, bucket_name: str, object_name: str):
        self.ensure_bucket(bucket_name)

        response = self._client.get_object(
            Bucket=bucket_name,
            Key=object_name,
        )
        return response["Body"]


client = MinioClient()
