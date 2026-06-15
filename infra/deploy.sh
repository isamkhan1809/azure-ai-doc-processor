#!/bin/bash
# Azure infrastructure deployment script for Azure AI Document Processor
set -e

# ── Configuration ─────────────────────────────────────────────────────────────
RESOURCE_GROUP="rg-doc-processor"
LOCATION="uksouth"
STORAGE_ACCOUNT="stadocprocessor$RANDOM"
FUNCTION_APP_NAME="func-doc-processor-$RANDOM"
DOC_INTEL_NAME="docintel-processor"
APP_SERVICE_PLAN="asp-doc-processor"

echo "=== Azure AI Document Processor — Infrastructure Deployment ==="
echo "Resource Group : $RESOURCE_GROUP"
echo "Location       : $LOCATION"
echo ""

# ── Login check ───────────────────────────────────────────────────────────────
az account show > /dev/null 2>&1 || { echo "Please run: az login"; exit 1; }

# ── Resource Group ────────────────────────────────────────────────────────────
echo "[1/6] Creating resource group..."
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none

# ── Storage Account ───────────────────────────────────────────────────────────
echo "[2/6] Creating Storage Account..."
az storage account create \
  --name "$STORAGE_ACCOUNT" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --sku Standard_LRS \
  --output none

STORAGE_CONN=$(az storage account show-connection-string \
  --name "$STORAGE_ACCOUNT" \
  --resource-group "$RESOURCE_GROUP" \
  --query connectionString -o tsv)

# Create blob containers
az storage container create --name "documents-input" --connection-string "$STORAGE_CONN" --output none
az storage container create --name "documents-processed" --connection-string "$STORAGE_CONN" --output none
echo "    Created containers: documents-input, documents-processed"

# ── Document Intelligence ─────────────────────────────────────────────────────
echo "[3/6] Creating Azure Document Intelligence resource..."
az cognitiveservices account create \
  --name "$DOC_INTEL_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --kind FormRecognizer \
  --sku S0 \
  --location "$LOCATION" \
  --yes \
  --output none

DOC_INTEL_ENDPOINT=$(az cognitiveservices account show \
  --name "$DOC_INTEL_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --query properties.endpoint -o tsv)

DOC_INTEL_KEY=$(az cognitiveservices account keys list \
  --name "$DOC_INTEL_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --query key1 -o tsv)

# ── App Service Plan ──────────────────────────────────────────────────────────
echo "[4/6] Creating App Service Plan..."
az functionapp plan create \
  --name "$APP_SERVICE_PLAN" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  --sku Y1 \
  --is-linux \
  --output none

# ── Function App ──────────────────────────────────────────────────────────────
echo "[5/6] Creating Function App..."
az functionapp create \
  --name "$FUNCTION_APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --storage-account "$STORAGE_ACCOUNT" \
  --plan "$APP_SERVICE_PLAN" \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --output none

# ── App Settings ──────────────────────────────────────────────────────────────
echo "[6/6] Configuring app settings..."
az functionapp config appsettings set \
  --name "$FUNCTION_APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --settings \
    "AZURE_STORAGE_CONNECTION_STRING=$STORAGE_CONN" \
    "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=$DOC_INTEL_ENDPOINT" \
    "AZURE_DOCUMENT_INTELLIGENCE_KEY=$DOC_INTEL_KEY" \
    "INPUT_CONTAINER=documents-input" \
    "PROCESSED_CONTAINER=documents-processed" \
    "RESULTS_TABLE=ProcessedDocuments" \
  --output none

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo "=== Deployment Complete ==="
echo "Storage Account     : $STORAGE_ACCOUNT"
echo "Function App        : $FUNCTION_APP_NAME"
echo "Document Intelligence: $DOC_INTEL_NAME"
echo ""
echo "Next steps:"
echo "  1. cd function_app && func azure functionapp publish $FUNCTION_APP_NAME"
echo "  2. python upload_client/upload.py --file your_document.pdf"
echo ""
echo "Copy these values to your local.settings.json:"
echo "  AZURE_STORAGE_CONNECTION_STRING: $STORAGE_CONN"
echo "  AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT: $DOC_INTEL_ENDPOINT"
