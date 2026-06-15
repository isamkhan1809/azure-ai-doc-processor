import os

from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential


class DocumentIntelligenceProcessor:
    def __init__(self, endpoint: str | None = None, key: str | None = None):
        ep = endpoint or os.environ["AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"]
        api_key = key or os.environ["AZURE_DOCUMENT_INTELLIGENCE_KEY"]
        self.client = DocumentAnalysisClient(
            endpoint=ep,
            credential=AzureKeyCredential(api_key),
        )

    def analyse_document(self, blob_url: str) -> dict:
        poller = self.client.begin_analyze_document_from_url("prebuilt-document", blob_url)
        result = poller.result()

        key_value_pairs = {}
        for kv in result.key_value_pairs:
            if kv.key and kv.value:
                key_value_pairs[kv.key.content] = {
                    "value": kv.value.content,
                    "confidence": round(kv.confidence, 3),
                }

        tables = []
        for table in result.tables:
            rows: dict[int, list[str]] = {}
            for cell in table.cells:
                rows.setdefault(cell.row_index, []).append(cell.content)
            tables.append({
                "row_count": table.row_count,
                "column_count": table.column_count,
                "rows": rows,
            })

        paragraphs = [p.content for p in result.paragraphs] if result.paragraphs else []

        confidence_scores = {}
        for page in result.pages:
            for word in page.words:
                # Rolling average confidence per page
                page_key = f"page_{page.page_number}"
                if page_key not in confidence_scores:
                    confidence_scores[page_key] = []
                confidence_scores[page_key].append(word.confidence)

        avg_confidence = {
            page: round(sum(scores) / len(scores), 3)
            for page, scores in confidence_scores.items()
            if scores
        }

        return {
            "page_count": len(result.pages),
            "key_value_pairs": key_value_pairs,
            "tables": tables,
            "paragraphs": paragraphs,
            "confidence_scores": avg_confidence,
        }
