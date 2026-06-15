#!/usr/bin/env python3
"""CLI tool to upload documents to Azure Blob Storage for processing."""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))
from processor.blob_handler import BlobHandler


def main():
    parser = argparse.ArgumentParser(
        description="Upload a document to Azure Blob Storage for AI processing"
    )
    parser.add_argument("--file", "-f", required=True, help="Path to the document to upload")
    parser.add_argument(
        "--container",
        "-c",
        default="documents-input",
        help="Blob container name (default: documents-input)",
    )
    parser.add_argument("--list", "-l", action="store_true", help="List documents in container")
    args = parser.parse_args()

    handler = BlobHandler()

    if args.list:
        docs = handler.list_documents(args.container)
        if not docs:
            print(f"No documents in container '{args.container}'")
        else:
            print(f"\nDocuments in '{args.container}':")
            for doc in docs:
                size_kb = doc["size_bytes"] / 1024
                print(f"  • {doc['name']} ({size_kb:.1f} KB) — {doc['last_modified']}")
        return

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    print(f"Uploading '{file_path.name}' ({file_path.stat().st_size / 1024:.1f} KB)...")
    url = handler.upload_document(str(file_path), args.container)
    print(f"\nDocument uploaded successfully.")
    print(f"The Azure Function will now trigger automatically to process this document.")
    print(f"Check Azure Table Storage '{os.environ.get('RESULTS_TABLE', 'ProcessedDocuments')}' for results.")


if __name__ == "__main__":
    main()
