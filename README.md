# AI SaaS Platform

A production-ready, multi-tenant SaaS platform for AI workflow orchestration, built with **FastAPI** (Backend) and **n8n** (Workflow Automation).

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.104.1-green.svg)
![n8n](https://img.shields.io/badge/n8n-latest-orange.svg)

## 🌟 Features

*   **Multi-Tenancy**: Complete data isolation with automatic tenant context.
*   **Authentication**: JWT-based auth with Role-Based Access Control (RBAC).
*   **AI Workflows**: Native integration with n8n for complex AI agent orchestration.
*   **Production Ready**: Rate limiting, audit logging, and security best practices.
*   **One-Command Deploy**: Unified deployment script for Local, Staging, and Production.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

1.  **System Tools**: `git`, `curl`, `mysql-client`
2.  **Runtime**:
    *   **Python 3.10+**: `python3 --version`
    *   **Node.js 18+** (for n8n): `node --version`
    *   **MySQL 8.0+**: Service must be running.
3.  **Global Packages**:
    *   `pip install virtualenv`
    *   `npm install -g n8n`

## 🚀 Quick Start (Local Setup)

We provide a universal deployment script that handles virtual environment creation, dependencies, database pathing, migrations, and starting services.

1.  **Clone the Repository**
    ```bash
    git clone <repository-url>
    cd fastAPI_n8n
    ```

2.  **Configure Environment**
    ```bash
    cp .env.example .env.local
    # Edit .env.local if you need to change database credentials
    ```

3.  **One-Command Setup & Run**
    ```bash
    ./scripts/deploy.sh local
    ```
    This script will:
    - Create and activate Python `venv`
    - Install dependencies
    - Run DB migrations
    - Start **n8n** (Port 5678) and **FastAPI** (Port 8000)

4.  **Verify Installation**
    - **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
    - **n8n Editor**: [http://localhost:5678](http://localhost:5678)

## ⚡ Manual Workflow Management

Since this project integrates with n8n, you may need to create and manage workflows manually during development.

### 1. Create a Workflow in n8n
1.  Open n8n at [http://localhost:5678](http://localhost:5678).
2.  Create a new workflow.
3.  Add a **Webhook** node:
    -   **Method**: `GET` or `POST` (match your API requirement).
    -   **Path**: e.g., `hello-print`.
    -   **URL**: `http://localhost:5678/webhook/hello-print`.
4.  Add your processing nodes (e.g., "Respond to Webhook").
5.  **Activate** the workflow.

### 2. Export Workflow to Project
To version control your workflows, save them to the `n8n/workflows/` directory.

```bash
# Export all workflows to the workflows directory
n8n export:workflow --all --output=n8n/workflows
```

### 3. Load Workflows (Migration)
When deploying to a new environment, import these files back into n8n:

```bash
# Import all workflows from the directory
n8n import:workflow --input=n8n/workflows --overwrite
```

## 🌍 Deployment Process

This guide covers deploying to **Staging** and **Production**.

### 1. Preparation
-   Ensure you have SSH access to the server.
-   Install Python 3.10+, Node.js 18+, and MySQL on the server.
-   Clone the repository to `/var/www/ai_saas_platform`.

### 2. Environment Configuration
Create the appropriate `.env` file for your environment (e.g., `.env.production`).

```bash
ENV=production
DATABASE_URL=mysql+pymysql://user:password@db-host/db_name
SECRET_KEY=STRONG_KEY
n8n_WEBHOOK_URL=https://n8n.yourdomain.com/webhook/
```

### 3. Deploy
Use the deployment script with the environment name:

```bash
# For Staging
./scripts/deploy.sh staging

# For Production
./scripts/deploy.sh production
```

### 4. Nginx Configuration
Configure Nginx to reverse proxy traffic to FastAPI (Port 8000) and n8n (Port 5678).

## 🧪 Testing

Run the automated test suite to verify system integrity:

```bash
source venv/bin/activate
pytest tests/ -v
```

## 📂 Project Structure

```
.
├── app/                    # FastAPI Application
├── n8n/
│   └── workflows/          # JSON Workflow definitions
├── scripts/
│   ├── deploy.sh           # Universal Deployment Script
│   └── migrate.py          # Database Migration Utility
├── tests/                  # Unit & Integration Tests
├── requirements.txt        # Python Dependencies
└── .env.local              # Local Configuration (Ignored by Git)
```
