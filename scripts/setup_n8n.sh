#!/bin/bash

# Exit on error
set -e

echo "Setting up n8n..."

# Ensure workflows directory exists
mkdir -p n8n/workflows

# Import Health Check workflow
if [ -f "n8n/workflows/health_check.json" ]; then
    echo "Importing Health Check workflow..."
    n8n import:workflow --input=n8n/workflows/health_check.json
else
    echo "Warning: n8n/workflows/health_check.json not found."
fi

echo "n8n setup complete."
