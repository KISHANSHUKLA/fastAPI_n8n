#!/bin/bash

# MySQL Database Setup Script for AI SaaS Platform
# This script creates the database and user for local development

echo "=== AI SaaS Platform - MySQL Setup ==="
echo ""
echo "This script will create:"
echo "  - Database: ai_saas_local"
echo "  - User: root"
echo "  - Password: dev.kishan"
echo ""
echo "You will be prompted for your MySQL root password."
echo ""

# Create database
mysql -u root -p <<EOF
CREATE DATABASE IF NOT EXISTS ai_saas_local CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'root'@'localhost' IDENTIFIED BY 'dev.kishan';
GRANT ALL PRIVILEGES ON ai_saas_local.* TO 'root'@'localhost';
FLUSH PRIVILEGES;

-- Verify
SHOW DATABASES LIKE 'ai_saas_local';
SELECT User, Host FROM mysql.user WHERE User = 'root';
EOF

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Testing connection..."
mysql -u root -pdev.kishan ai_saas_local -e "SELECT 'Connection successful!' AS status;"

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Database setup successful!"
    echo "✓ Connection test passed!"
else
    echo ""
    echo "✗ Connection test failed. Please check your MySQL configuration."
    exit 1
fi
