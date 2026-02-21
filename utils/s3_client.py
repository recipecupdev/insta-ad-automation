"""
AWS S3 client for media storage and presigned URLs.
"""

import os
import boto3
from typing import Optional
import structlog

logger = structlog.get_logger()


class S3Client:
    """
    S3 client for uploading media and generating presigned URLs.
    """
    
    def __init__(self):
        self.bucket_name = os.getenv("S3_BUCKET_NAME")
        self.region = os.getenv("AWS_REGION", "ap-south-1")
        
        if not self.bucket_name:
            raise ValueError("S3_BUCKET_NAME must be set")
        
        self.s3_client = boto3.client(
            's3',
            region_name=self.region,
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
        )
    
    def upload_file(
        self,
        local_path: str,
        s3_key: Optional[str] = None
    ) -> str:
        """
        Upload file to S3.
        
        Args:
            local_path: Path to local file
            s3_key: Optional S3 key (defaults to filename)
            
        Returns:
            S3 key of uploaded file
        """
        if not s3_key:
            s3_key = os.path.basename(local_path)
        
        logger.info("s3_upload_start", local_path=local_path, s3_key=s3_key)
        
        self.s3_client.upload_file(
            local_path,
            self.bucket_name,
            s3_key,
            ExtraArgs={'ContentType': self._get_content_type(local_path)}
        )
        
        logger.info("s3_upload_success", s3_key=s3_key)
        
        return s3_key
    
    def generate_presigned_url(
        self,
        s3_key: str,
        expiration: int = 3600
    ) -> str:
        """
        Generate presigned URL for S3 object.
        
        Args:
            s3_key: S3 key
            expiration: URL expiration in seconds (default: 1 hour)
            
        Returns:
            Presigned URL
        """
        url = self.s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': self.bucket_name,
                'Key': s3_key
            },
            ExpiresIn=expiration
        )
        
        logger.info("presigned_url_generated", s3_key=s3_key, expiration=expiration)
        
        return url
    
    def upload_and_get_url(
        self,
        local_path: str,
        expiration: int = 3600
    ) -> str:
        """
        Upload file and get presigned URL in one call.
        
        Args:
            local_path: Path to local file
            expiration: URL expiration in seconds
            
        Returns:
            Presigned URL
        """
        s3_key = self.upload_file(local_path)
        return self.generate_presigned_url(s3_key, expiration)
    
    def _get_content_type(self, filepath: str) -> str:
        """Get content type from file extension."""
        ext = os.path.splitext(filepath)[1].lower()
        content_types = {
            '.mp4': 'video/mp4',
            '.mp3': 'audio/mpeg',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png'
        }
        return content_types.get(ext, 'application/octet-stream')


# Convenience functions
def upload_to_s3(local_path: str) -> str:
    """Upload file to S3 and return presigned URL."""
    client = S3Client()
    return client.upload_and_get_url(local_path)
