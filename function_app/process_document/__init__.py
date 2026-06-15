import logging
import os
import uuid
import json
from datetime import datetime, timezone

import azure.functions as func
from azure.storage.blob import BlobServiceClient
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.data.tables import TableServiceClient

logger = logging.getLogger(__name__)


def main(myblob: func.InputStream) -> None:
    blob_name = myblob.name.split("/")[-1]
    logger.info(f"Processing blob: {blob_name} ({myblob.length} bytes)")

    connection_string = os.environ["AZURE_STORAGE_CONNECTION_STRING"]
    doc_intel_endpoint = os.environ["AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"]
    doc_intel_key = os.environ["AZURE_DOCUMENT_INTELLIGENCE_KEY"]
    processed_container = os.environ.get("PROCESSED_CONTAINER", "documents-processed")
    results_table = os.environ.get("RESULTS_TABLE", "ProcessedDocuments")

    blob_service = BlobServiceClient.from_connection_string(connection_string)

    # Read blob content
    content = myblob.read()

    # Analyse with Document Intelligence
    doc_intel_client = DocumentAnalysisClient(
        endpoint=doc_intel_endpoint,
        credential=AzureKeyCredential(doc_intel_key),
    )

    doc_id = str(uuid.uuid4())
    extracted = _analyse_document(doc_intel_client, content, blob_name)

    # Store result in Table Storage
    _store_result(connection_string, results_table, doc_id, blob_name, extracted)

    # Move blob to processed container
    _move_blob(blob_service, content, blob_name, processed_container)

    logger.info(f"Finished processing {blob_name} → doc_id={doc_id}")


def _analyse_document(client: DocumentAnalysisClient, content: bytes, filename: str) -> dict:
    poller = client.begin_analyze_document("prebuilt-document", content)
    result = poller.result()

    key_value_pairs = {}
    for kv_pair in result.key_value_pairs:
        if kv_pair.key and kv_pair.value:
            key = kv_pair.key.content
            value = kv_pair.value.content
            confidence = kv_pair.confidence
            key_value_pairs[key] = {"value": value, "confidence": round(confidence, 3)}

    tables = []
    for table in result.tables:
        rows = {}
        for cell in table.cells:
            row_idx = cell.row_index
            if row_idx not in rows:
                rows[row_idx] = []
            rows[row_idx].append(cell.content)
        tables.append({"row_count": table.row_count, "column_count": table.column_count, "rows": rows})

    paragraphs = [p.content for p in result.paragraphs] if result.paragraphs else []

    return {
        "filename": filename,
        "page_count": len(result.pages),
        "key_value_pairs": key_value_pairs,
        "tables": tables,
        "paragraphs": paragraphs[:50],
        "processed_at": datetime.now(timezone.utc).isoformat(),
    }


def _store_result(connection_string: str, table_name: str, doc_id: str, blob_name: str, data: dict) -> None:
    table_service = TableServiceClient.from_connection_string(connection_string)
    table_client = table_service.get_table_client(table_name)

    try:
        table_client.create_table()
    except Exception:
        pass  # Table already exists

    entity = {
        "PartitionKey": "documents",
        "RowKey": doc_id,
        "BlobName": blob_name,
        "PageCount": data.get("page_count", 0),
        "ProcessedAt": data.get("processed_at", ""),
        "ExtractedData": json.dumps(data),
    }
    table_client.upsert_entity(entity)


def _move_blob(blob_service: BlobServiceClient, content: bytes, blob_name: str, dest_container: str) -> None:
    try:
        dest_client = blob_service.get_blob_client(container=dest_container, blob=blob_name)
        dest_client.upload_blob(content, overwrite=True)
    except Exception as e:
        logger.warning(f"Could not move blob to processed container: {e}")
