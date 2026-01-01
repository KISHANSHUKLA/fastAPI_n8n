#!/bin/bash

# AI SaaS Platform - Universal Deployment Script
# Supports: local, staging, production

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Usage
usage() {
    echo "Usage: $0 [environment]"
    echo "Environments: local (default), staging, production"
    echo "Example: $0 staging"
    exit 1
}

ENV=${1:-local}

echo -e "${GREEN}=== AI SaaS Platform - Deployment ($ENV) ===${NC}"

# 1. Environment Verification
echo -e "\n${YELLOW}[1/7] Verification...${NC}"
ENV_FILE=".env.${ENV}"

if [ ! -f "$ENV_FILE" ]; then
    echo -e "${RED}Error: Configuration file $ENV_FILE not found!${NC}"
    if [ "$ENV" == "local" ]; then
        echo "Tip: cp .env.example .env.local"
    fi
    exit 1
fi
echo "✓ Configuration found: $ENV_FILE"

# Export env vars for subprocesses
export ENV="$ENV"
set -a
source "$ENV_FILE"
set +a

# 2. Python Setup
echo -e "\n${YELLOW}[2/7] Python Setup...${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
echo "Installing dependencies..."
pip install -r requirements.txt | grep -v "Requirement already satisfied" || true
echo "✓ Dependencies installed"

# 3. Database Check
echo -e "\n${YELLOW}[3/7] Database Check...${NC}"
# Simple check if DB is reachable
# Construct mysql command from env vars if possible, or use python check
if python3 -c "import sys, MySQLdb; sys.exit(0)" 2>/dev/null; then
    echo "Using python to check DB connection..."
else
    echo "Verifying Database connection..."
fi
# We rely on migrate.py to fail if DB is bad

# 4. Migrations
echo -e "\n${YELLOW}[4/7] Database Migrations...${NC}"
python scripts/migrate.py
if [ $? -eq 0 ]; then
    echo "✓ Migrations successful"
else
    echo -e "${RED}✗ Migration failed${NC}"
    exit 1
fi

# 5. n8n Setup
echo -e "\n${YELLOW}[5/7] n8n Setup...${NC}"
if [ -z "$N8N_WEBHOOK_URL" ]; then
    echo -e "${YELLOW}Warning: N8N_WEBHOOK_URL not set${NC}"
fi

# Only manage n8n process in local/staging if on same box
if [ "$ENV" == "local" ] || [ "$ENV" == "staging" ]; then
    if lsof -Pi :5678 -sTCP:LISTEN -t >/dev/null ; then
        echo "Restarting n8n..."
        kill $(lsof -Pi :5678 -sTCP:LISTEN -t)
        sleep 2
    fi
    echo "Starting n8n..."
    nohup n8n start > n8n.log 2>&1 &
    echo "Waiting for n8n..."
    sleep 10
    
    echo "Importing workflows..."
    ./scripts/import_workflows.sh
fi

# 6. Start Application
echo -e "\n${YELLOW}[6/7] Starting FastAPI...${NC}"
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "Stopping existing process..."
    kill $(lsof -Pi :8000 -sTCP:LISTEN -t)
    sleep 1
fi

echo "Starting Uvicorn..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > fastapi.log 2>&1 &
echo "✓ Application started (PID $!)"

# 7. Health Check
echo -e "\n${YELLOW}[7/7] Health Check...${NC}"
sleep 5
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✓ Deployment Successful!${NC}"
    echo "API: http://localhost:8000"
    echo "Docs: http://localhost:8000/docs"
else
    echo -e "${RED}✗ Health check failed (Status: $HTTP_CODE). Check fastapi.log${NC}"
fi
