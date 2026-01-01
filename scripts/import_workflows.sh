#!/bin/bash

# Exit on error
set -e

echo "Importing n8n workflows..."

# Import all workflows from the directory
if [ -d "n8n/workflows" ]; then
    # Iterate through all JSON files
    for file in n8n/workflows/*.json; do
        if [ -f "$file" ]; then
             echo "Importing $file..."
             n8n import:workflow --input="$file"
             
             # Extract ID using python for reliability
             workflow_id=$(python3 -c "import sys, json; print(json.load(open('$file')).get('id', ''))" 2>/dev/null)
             
             if [ ! -z "$workflow_id" ]; then
                 echo "Activating workflow ID: $workflow_id"
                 n8n update:workflow --id="$workflow_id" --active=true || true
             fi
        fi
    done
else
    echo "Directory n8n/workflows does not exist."
fi

echo "Import complete."
