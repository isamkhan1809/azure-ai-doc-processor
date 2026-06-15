<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,8,12,14,16&height=200&section=header&text=Azure%20AI%20Document%20Processor&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Blob%20Storage%20%7C%20Document%20Intelligence%20%7C%20Azure%20Functions&descAlignY=60&descAlign=50" width="100%"/>

</div>

<div align="center">

[![Typing SVG](https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=22&duration=3000&pause=800&color=0078D4&center=true&vCenter=true&multiline=false&repeat=true&width=700&lines=Azure+AI+Document+Processor;Azure+Functions+%7C+Blob+Storage+%7C+Form+Recognizer;Upload+%E2%86%92+Extract+%E2%86%92+Store+%E2%86%92+Query;Enterprise+Document+Intelligence+Pipeline)](https://git.io/typing-svg)

</div>

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Azure](https://img.shields.io/badge/Microsoft_Azure-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)
![Azure Functions](https://img.shields.io/badge/Azure_Functions-0062AD?style=flat-square&logo=azurefunctions&logoColor=white)
![Document Intelligence](https://img.shields.io/badge/Document_Intelligence-00BCF2?style=flat-square&logo=microsoftazure&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-7c3aed?style=flat-square)

</div>

---

## ◈ Overview

<table>
<tr><td>

An end-to-end **Azure-native document processing pipeline** that automatically extracts structured data from any document type. Upload a PDF, Word doc, or image to Azure Blob Storage — an Azure Function triggers instantly, sends it through **Azure Document Intelligence** (Form Recognizer), and stores the extracted key-value pairs, tables, and paragraphs in **Azure Table Storage** for immediate querying.

Built for enterprise-scale document automation: invoices, contracts, research papers, forms — any document becomes structured, queryable data in seconds.

</td></tr>
</table>

---

## ◈ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Azure AI Document Processor                   │
│                                                                  │
│  ┌──────────────┐   Blob Upload   ┌─────────────────────────┐   │
│  │   CLI Tool   │ ──────────────► │  Azure Blob Storage     │   │
│  │  upload.py   │                 │  [documents-input]      │   │
│  └──────────────┘                 └────────────┬────────────┘   │
│                                                │ BlobTrigger    │
│                                                ▼                │
│                                  ┌─────────────────────────┐   │
│                                  │   Azure Function         │   │
│                                  │   process_document/      │   │
│                                  └────────────┬────────────┘   │
│                                               │                 │
│                          ┌────────────────────┼──────────────┐  │
│                          ▼                    ▼              ▼  │
│              ┌───────────────────┐  ┌───────────────┐  ┌──────┐ │
│              │ Document          │  │ Table Storage │  │ Blob │ │
│              │ Intelligence      │  │ (Results)     │  │ Move │ │
│              │ (Form Recognizer) │  └───────────────┘  └──────┘ │
│              └───────────────────┘                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## ◈ Features

- **Blob Trigger Automation** — zero-polling, event-driven processing fires the moment a document lands
- **Prebuilt Document Model** — extracts key-value pairs, tables, paragraphs with confidence scores
- **Multi-format Support** — PDFs, images (JPG, PNG, TIFF), Word documents
- **Table Storage Results** — structured JSON stored per document with metadata
- **Auto-move Pipeline** — processed docs automatically moved to `documents-processed` container
- **CLI Upload Tool** — `python upload.py --file invoice.pdf` — that's it
- **One-command Deploy** — `bash infra/deploy.sh` provisions all Azure resources

---

## ◈ Prerequisites

- Azure subscription (free tier works)
- Azure CLI (`az login`)
- Azure Functions Core Tools v4
- Python 3.11+

---

## ◈ Quick Start

### 1 — Deploy Azure Infrastructure
```bash
bash infra/deploy.sh
```
This creates: Resource Group → Storage Account → Containers → Document Intelligence → Function App

### 2 — Configure Environment
```bash
cp .env.example .env
# Fill in the values printed by deploy.sh
```

### 3 — Deploy the Function
```bash
cd function_app
pip install -r requirements.txt
func azure functionapp publish <FUNCTION_APP_NAME>
```

### 4 — Upload a Document
```bash
pip install -r upload_client/requirements.txt
python upload_client/upload.py --file path/to/document.pdf
```

### 5 — Query Results
Results are stored in Azure Table Storage under the `ProcessedDocuments` table, queryable via Azure Portal or the Python SDK.

---

## ◈ Environment Variables

| Variable | Description |
|:---|:---|
| `AZURE_STORAGE_CONNECTION_STRING` | Full connection string for your storage account |
| `AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT` | Document Intelligence resource endpoint URL |
| `AZURE_DOCUMENT_INTELLIGENCE_KEY` | Document Intelligence API key |
| `INPUT_CONTAINER` | Blob container for incoming documents (default: `documents-input`) |
| `PROCESSED_CONTAINER` | Blob container for processed documents (default: `documents-processed`) |
| `RESULTS_TABLE` | Table Storage table name (default: `ProcessedDocuments`) |

---

## ◈ Tech Stack

<div align="center">

<a href="https://azure.microsoft.com"><img src="https://skillicons.dev/icons?i=azure&theme=dark" width="48"/></a>
<a href="https://python.org"><img src="https://skillicons.dev/icons?i=python&theme=dark" width="48"/></a>

![Azure Functions](https://img.shields.io/badge/Azure_Functions-v4-0062AD?style=flat-square&logo=azurefunctions&logoColor=white)
![Document Intelligence](https://img.shields.io/badge/Form_Recognizer-prebuilt--document-00BCF2?style=flat-square&logo=microsoftazure&logoColor=white)
![Blob Storage](https://img.shields.io/badge/Blob_Storage-Event_Trigger-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)
![Table Storage](https://img.shields.io/badge/Table_Storage-Results_Store-0078D4?style=flat-square&logo=microsoftazure&logoColor=white)

</div>

---

## ◈ Project Structure

```
azure-ai-doc-processor/
├── function_app/
│   ├── host.json                          # Azure Functions v2 config
│   ├── local.settings.json.example        # Local dev settings template
│   ├── requirements.txt                   # Function dependencies
│   └── process_document/
│       ├── __init__.py                    # Blob trigger handler
│       └── function.json                  # Trigger binding config
├── processor/
│   ├── blob_handler.py                    # Upload/download/list blobs
│   ├── document_intelligence.py           # Document analysis client
│   └── result_store.py                    # Table Storage read/write
├── upload_client/
│   ├── upload.py                          # CLI upload tool
│   └── requirements.txt
├── infra/
│   └── deploy.sh                          # One-command Azure deployment
└── .env.example
```

---

<div align="center">

*"From unstructured to queryable in seconds — enterprise document intelligence at cloud scale."*

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,8,12,14,16&height=120&section=footer&animation=fadeIn" width="100%"/>

</div>
