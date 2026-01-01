#!/bin/bash

# AI SaaS Platform - Stop Deployment Script
# Stops FastAPI and n8n services

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${YELLOW}Stopping Services...${NC}"

# Stop FastAPI
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    pid=$(lsof -Pi :8000 -sTCP:LISTEN -t)
    echo "Stopping FastAPI (PID $pid)..."
    kill $pid
    echo -e "${GREEN}✓ FastAPI stopped${NC}"
else
    echo "FastAPI is not running."
fi

# Stop n8n
if lsof -Pi :5678 -sTCP:LISTEN -t >/dev/null ; then
    pid=$(lsof -Pi :5678 -sTCP:LISTEN -t)
    echo "Stopping n8n (PID $pid)..."
    kill $pid
    echo -e "${GREEN}✓ n8n stopped${NC}"
else
    echo "n8n is not running."
fi

echo -e "\n${GREEN}=== Services Stopped ===${NC}"
