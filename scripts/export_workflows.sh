#!/bin/bash

# Exit on error
set -e

echo "Exporting all n8n workflows..."

# Create directory if it doesn't exist
mkdir -p n8n/workflows

# Export all workflows to separate files in the directory
# --backup implies --all --pretty --separate
n8n export:workflow --backup --output=n8n/workflows/

echo "Export complete. Workflows saved in n8n/workflows/"
ls -l n8n/workflows/
