import os
from pathlib import Path

from azure.storage.blob import BlobServiceClient, ContentSettings


class BlobHandler:
    def __init__(self, connection_string: str | None = None):
        conn_str = connection_string or os.environ["AZURE_STORAGE_CONNECTION_STRING"]
        self.client = BlobServiceClient.from_connection_string(conn_str)

    def upload_document(self, file_path: str, container_name: str = "documents-input") -> str:
        path = Path(file_path)
        blob_name = path.name

        container_client = self.client.get_container_client(container_name)
        try:
            container_client.create_container()
        except Exception:
            pass

        blob_client = self.client.get_blob_client(container=container_name, blob=blob_name)

        content_type = "application/pdf" if path.suffix.lower() == ".pdf" else "application/octet-stream"
        with open(file_path, "rb") as f:
            blob_client.upload_blob(
                f,
                overwrite=True,
                content_settings=ContentSettings(content_type=content_type),
            )

        url = blob_client.url
        print(f"Uploaded '{blob_name}' to container '{container_name}'")
        print(f"Blob URL: {url}")
        return url

    def list_documents(self, container_name: str = "documents-input") -> list[dict]:
        container_client = self.client.get_container_client(container_name)
        blobs = []
        for blob in container_client.list_blobs():
            blobs.append({
                "name": blob.name,
                "size_bytes": blob.size,
                "last_modified": blob.last_modified.isoformat() if blob.last_modified else None,
                "content_type": blob.content_settings.content_type if blob.content_settings else None,
            })
        return blobs

    def download_document(self, blob_name: str, container_name: str = "documents-input") -> bytes:
        blob_client = self.client.get_blob_client(container=container_name, blob=blob_name)
        return blob_client.download_blob().readall()
