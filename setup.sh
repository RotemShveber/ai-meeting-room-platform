#!/bin/bash

# Siemens AI Engineer Project - Automated Setup Script
# This script sets up the entire project end-to-end

set -e  # Exit on error

echo "======================================================================"
echo "  SIEMENS AI ENGINEER PROJECT - AUTOMATED SETUP"
echo "======================================================================"
echo ""

# Color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Docker is not installed. Please install Docker first.${NC}"
    echo "  Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}✗ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    echo "  Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose are installed${NC}"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠  .env file not found. Creating from template...${NC}"
    cp .env.example .env
    echo ""
    echo -e "${YELLOW}⚠  IMPORTANT: Please edit .env and add your Anthropic API key${NC}"
    echo "   Open .env and set: ANTHROPIC_API_KEY=your_key_here"
    echo ""
    read -p "Press Enter after you've added your API key to continue..."
fi

# Verify API key is set
if grep -q "your_anthropic_api_key_here" .env; then
    echo -e "${RED}✗ Please set your Anthropic API key in .env file${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Environment configuration ready${NC}"
echo ""

# Create data directory if it doesn't exist
mkdir -p data

# Step 1: Generate Sample PDFs
echo "======================================================================"
echo "  STEP 1: GENERATING SAMPLE PDF DOCUMENTS"
echo "======================================================================"
echo ""

if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo -e "${RED}✗ Python is not installed. Please install Python 3.11+${NC}"
    exit 1
fi

echo "Installing reportlab for PDF generation..."
$PYTHON_CMD -m pip install reportlab --quiet

echo "Generating sample PDF documents..."
$PYTHON_CMD data/generate_sample_pdfs.py

echo ""
echo -e "${GREEN}✓ Sample PDFs generated successfully${NC}"
echo ""

# Step 2: Initialize Database
echo "======================================================================"
echo "  STEP 2: INITIALIZING DATABASE"
echo "======================================================================"
echo ""

echo "Installing MCP server dependencies..."
$PYTHON_CMD -m pip install -r requirements-mcp.txt --quiet

echo "Generating sample data (meeting rooms, users, bookings)..."
$PYTHON_CMD data/generate_sample_data.py

echo ""
echo -e "${GREEN}✓ Database initialized with sample data${NC}"
echo ""

# Step 3: Build Docker Containers
echo "======================================================================"
echo "  STEP 3: BUILDING DOCKER CONTAINERS"
echo "======================================================================"
echo ""

echo "Building Docker containers (this may take a few minutes)..."
docker-compose build

echo ""
echo -e "${GREEN}✓ Docker containers built successfully${NC}"
echo ""

# Step 4: Test MCP Server
echo "======================================================================"
echo "  STEP 4: TESTING MCP SERVER"
echo "======================================================================"
echo ""

echo "Testing MCP server CLI..."
$PYTHON_CMD mcp_server/cli.py list-rooms

echo ""
echo -e "${GREEN}✓ MCP server is working correctly${NC}"
echo ""

# Summary
echo "======================================================================"
echo "  SETUP COMPLETE!"
echo "======================================================================"
echo ""
echo -e "${GREEN}✓ All components are ready to use!${NC}"
echo ""
echo "What's been set up:"
echo "  ✓ Sample PDF documents (3 technical guides)"
echo "  ✓ SQLite database with meeting rooms and bookings"
echo "  ✓ Docker containers for MCP server and RAG pipeline"
echo ""
echo "Next Steps:"
echo ""
echo "1. START THE SYSTEM:"
echo "   docker-compose up"
echo ""
echo "2. TEST MCP SERVER (in another terminal):"
echo "   python mcp_server/cli.py list-rooms"
echo "   python mcp_server/cli.py check-availability \"2024-04-15T14:00:00\" \"2024-04-15T15:00:00\""
echo ""
echo "3. TEST RAG CHATBOT:"
echo "   docker exec -it siemens-rag python rag_pipeline/chatbot.py"
echo ""
echo "4. READ THE DOCUMENTATION:"
echo "   - docs/SETUP_GUIDE.md - Complete usage guide"
echo "   - docs/TECHNICAL_EXPLANATION.md - Deep technical dive"
echo ""
echo "======================================================================"
echo ""
echo "For your Siemens interview on April 12-13:"
echo "  • Review docs/TECHNICAL_EXPLANATION.md thoroughly"
echo "  • Practice explaining the RAG pipeline architecture"
echo "  • Be ready to demonstrate the MCP server"
echo "  • Understand the database schema and indexing strategy"
echo ""
echo "Good luck with your interview! 🚀"
echo "======================================================================"
