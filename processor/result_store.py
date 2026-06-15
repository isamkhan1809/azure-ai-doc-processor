import json
import os
from datetime import datetime, timezone

from azure.data.tables import TableServiceClient


class ResultStore:
    def __init__(self, connection_string: str | None = None, table_name: str = "ProcessedDocuments"):
        conn_str = connection_string or os.environ["AZURE_STORAGE_CONNECTION_STRING"]
        self.table_name = table_name
        self.service = TableServiceClient.from_connection_string(conn_str)
        self.table = self.service.get_table_client(table_name)
        self._ensure_table()

    def _ensure_table(self) -> None:
        try:
            self.table.create_table()
        except Exception:
            pass

    def store_result(self, doc_id: str, extracted_data: dict) -> None:
        entity = {
            "PartitionKey": "documents",
            "RowKey": doc_id,
            "Filename": extracted_data.get("filename", "unknown"),
            "PageCount": extracted_data.get("page_count", 0),
            "ProcessedAt": datetime.now(timezone.utc).isoformat(),
            "ExtractedData": json.dumps(extracted_data),
        }
        self.table.upsert_entity(entity)
        print(f"Stored result for doc_id={doc_id}")

    def get_result(self, doc_id: str) -> dict | None:
        try:
            entity = self.table.get_entity(partition_key="documents", row_key=doc_id)
            data = json.loads(entity["ExtractedData"])
            return data
        except Exception:
            return None

    def list_results(self) -> list[dict]:
        entities = self.table.list_entities()
        results = []
        for entity in entities:
            results.append({
                "doc_id": entity["RowKey"],
                "filename": entity.get("Filename", ""),
                "page_count": entity.get("PageCount", 0),
                "processed_at": entity.get("ProcessedAt", ""),
            })
        return results
