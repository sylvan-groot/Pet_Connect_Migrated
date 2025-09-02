import environ
from minio import Minio
from minio.error import S3Error
from django.conf import settings
import uuid

if settings.MINIO_BUCKET_NAME != '':
    minio_client = Minio(
        endpoint=settings.MINIO_URL,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE  # Set to True if using HTTPS
    )
    env = environ.Env()
    environ.Env.read_env('.env')

def upload_image(file):
    """
    Uploads a file to MinIO and returns the public URL.

    Args:
        file: File object to be uploaded.

    Returns:
        str: The public URL of the uploaded file.

    Raises:
        Exception: If any error occurs during upload.
    """
    bucket_name = settings.MINIO_BUCKET_NAME
    # bucket_name = settings.MINIO_BUCKET_NAME
    file_name = f"{uuid.uuid4()}/{file.name}"

    # Ensure the bucket exists
    try:
        if not minio_client.bucket_exists(bucket_name):
            minio_client.make_bucket(bucket_name)
    except S3Error as e:
        raise Exception(f"Error checking/creating bucket: {str(e)}")

    # Upload the file
    try:
        minio_client.put_object(
            bucket_name,
            file_name,
            file,
            length=file.size,
            content_type=file.content_type
        )
    except S3Error as e:
        raise Exception(f"Failed to upload file: {str(e)}")

    url = env("MINIO_PUBLIC", default=settings.MINIO_URL)

    if url is not None:
        return f"{url}/{bucket_name}/{file_name}"
    else:
        return f"http://{settings.MINIO_URL}/{bucket_name}/{file_name}"


def delete_image(file_url):
    """
    Deletes a file from the MinIO bucket.

    Args:
        file_url: url of the File object to be deleted.

    Raises:
        Exception: If any error occurs during deletion.
    """
    bucket_name = settings.MINIO_BUCKET_NAME

    # Extract the object name from the URL (depends on your URL structure)
    object_name = file_url.split(f"{bucket_name}/")[-1]

    try:
        minio_client.remove_object(bucket_name, object_name)
    except S3Error as e:
        raise Exception(f"Error deleting file from MinIO: {str(e)}")
