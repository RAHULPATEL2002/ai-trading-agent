#!/bin/bash

# Trading Platform Backend - Quick Start Script
# This script sets up and runs the trading platform backend

set -e

echo "🚀 Trading Platform Backend - Quick Start"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found. Please install Python 3.11+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python ${PYTHON_VERSION}${NC}"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠ .env file created. Please edit it with your configuration:${NC}"
    echo "  nano .env"
    echo ""
    echo -e "${YELLOW}Key variables to configure:${NC}"
    echo "  - DATABASE_URL (PostgreSQL connection string)"
    echo "  - REDIS_URL (Redis connection string)"
    echo "  - CORS_ORIGINS (Allowed domains)"
    echo ""
    read -p "Continue with development database? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Set up for local development with SQLite
        sed -i 's|DATABASE_URL=postgresql://.*|DATABASE_URL=sqlite:///./trading.db|' .env
        echo -e "${GREEN}✓ Configured for local SQLite database${NC}"
    fi
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

echo ""
echo "🌐 Starting application..."
echo "=========================================="
echo ""
echo -e "${GREEN}✓ Application ready!${NC}"
echo ""
echo "API Documentation:"
echo "  📚 Swagger UI: http://localhost:8000/docs"
echo "  📖 ReDoc: http://localhost:8000/redoc"
echo ""
echo "Health Check:"
echo "  🏥 http://localhost:8000/api/v1/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the application
python main.py
