from azure.storage.blob import BlobServiceClient, ContentSettings
import os
import mimetypes
import environ
from urllib.parse import urlparse

env = environ.Env()
environ.Env.read_env('.env')

AZURE_STORAGE_CONNECTION_STRING = env(
    "AZURE_CONNECTION_STRING",
    default="DefaultEndpointsProtocol=https;AccountName=placeholder;AccountKey=placeholder;EndpointSuffix=core.windows.net"
)
CONTAINER_NAME = env("AZURE_CONTAINER_NAME",default="petfiles")

blob_service_client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)

container_client = blob_service_client.get_container_client(CONTAINER_NAME)
if not container_client.exists():
    container_client.create_container()


def upload_image(file):
    """
    Uploads an image to Azure Blob Storage and returns the URL to access it.

    :param file: File object or file path of the image to upload.
    :return: URL of the uploaded image.
    """
    try:
        # Determine blob name
        blob_name = os.path.basename(file) if isinstance(file, str) else file.name

        # Determine content type dynamically
        content_type, _ = mimetypes.guess_type(blob_name)
        if not content_type:
            content_type = "application/octet-stream"  # Default content type

        # Get blob client
        blob_client = container_client.get_blob_client(blob_name)

        # Upload the image
        if isinstance(file, str):
            with open(file, "rb") as data:
                blob_client.upload_blob(data, overwrite=True, content_settings=ContentSettings(content_type=content_type))
        else:
            blob_client.upload_blob(file, overwrite=True, content_settings=ContentSettings(content_type=content_type))

        # Generate the blob URL
        blob_url = f"{blob_client.url}"

        return blob_url

    except Exception as e:
        print(f"Failed to upload image: {e}")
        return None


def delete_image(blob_url):
    """
    Deletes an image from Azure Blob Storage using its URL.

    :param blob_url: URL of the blob to delete.
    :return: None
    """
    try:
        # Parse the blob name from the URL
        parsed_url = urlparse(blob_url)
        blob_name = parsed_url.path.lstrip(f"/{CONTAINER_NAME}/")

        # Get blob client
        blob_client = container_client.get_blob_client(blob_name)

        # Delete the blob
        blob_client.delete_blob()

        print(f"Image deleted successfully: {blob_name}")

    except Exception as e:
        print(f"Failed to delete image: {e}")


