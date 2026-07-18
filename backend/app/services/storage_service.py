import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from app.core.config import settings
from app.core.logging import logger


class StorageService:
    def __init__(self):
        self.s3_client = boto3.client(
            "s3",
            endpoint_url=settings.MINIO_ENDPOINT,
            aws_access_key_id=settings.MINIO_ROOT_USER,
            aws_secret_access_key=settings.MINIO_ROOT_PASSWORD,
            config=Config(signature_version="s3v4"),
            region_name="us-east-1"
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME

    def ensure_bucket_exists(self) -> None:
        """Create storage bucket if it doesn't already exist in MinIO."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
        except ClientError:
            try:
                self.s3_client.create_bucket(Bucket=self.bucket_name)
                logger.info(f"Storage bucket '{self.bucket_name}' initialized.")
            except Exception as e:
                logger.exception(
                    f"Fatal error during S3 bucket initialization: {str(e)}"
                )

    def upload_file(self, content: bytes, object_key: str) -> str:
        """Upload file bytes to MinIO and return the object storage key."""
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=content
            )
            return object_key
        except Exception as e:
            logger.error(f"Failed S3 upload for key '{object_key}': {str(e)}")
            raise

    def download_file(self, object_key: str) -> bytes:
        """Retrieve file bytes from MinIO."""
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name, Key=object_key
            )
            return response["Body"].read()
        except Exception as e:
            logger.error(f"Failed S3 download for key '{object_key}': {str(e)}")
            raise

    def delete_file(self, object_key: str) -> bool:
        """Remove file from MinIO storage."""
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_key)
            return True
        except Exception as e:
            logger.error(f"Failed S3 delete for key '{object_key}': {str(e)}")
            return False
