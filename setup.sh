#!/bin/bash

# AI Linux Agent Setup Script
# This script helps set up the AI Linux Agent on your system

set -e

echo "========================================"
echo "AI Linux Agent - Setup Script"
echo "========================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.10"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then 
    echo -e "${RED}Error: Python 3.10+ is required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"

# Check if Ollama is installed
echo ""
echo "Checking Ollama installation..."
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓ Ollama is installed${NC}"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags &> /dev/null; then
        echo -e "${GREEN}✓ Ollama is running${NC}"
    else
        echo -e "${YELLOW}⚠ Ollama is installed but not running${NC}"
        echo "Start it with: ollama serve"
    fi
else
    echo -e "${YELLOW}⚠ Ollama is not installed${NC}"
    echo "Install it with: curl -fsSL https://ollama.com/install.sh | sh"
fi

# Check for required model
echo ""
echo "Checking for LLM model..."
if command -v ollama &> /dev/null; then
    if ollama list | grep -q "qwen2.5:1.5b"; then
        echo -e "${GREEN}✓ qwen2.5:1.5b model found${NC}"
    else
        echo -e "${YELLOW}⚠ qwen2.5:1.5b model not found${NC}"
        read -p "Do you want to pull it now? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            ollama pull qwen2.5:1.5b
        fi
    fi
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}Error: requirements.txt not found${NC}"
    exit 1
fi

# Make CLI executable
echo ""
echo "Setting up CLI..."
chmod +x cli/agentctl.py
echo -e "${GREEN}✓ CLI is now executable${NC}"

# Create database directory
echo ""
echo "Creating database directory..."
mkdir -p ~/.ai-agent
echo -e "${GREEN}✓ Database directory created at ~/.ai-agent${NC}"

# Ask about systemd service
echo ""
read -p "Do you want to set up systemd service for autostart? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    mkdir -p ~/.config/systemd/user/
    
    # Update service file with current directory
    CURRENT_DIR=$(pwd)
    sed "s|WorkingDirectory=.*|WorkingDirectory=$CURRENT_DIR|g" service/ai-agent.service > ~/.config/systemd/user/ai-agent.service
    
    systemctl --user daemon-reload
    systemctl --user enable ai-agent.service
    
    echo -e "${GREEN}✓ Systemd service installed${NC}"
    echo "Start it with: systemctl --user start ai-agent.service"
fi

# Summary
echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Start the server: python3 -m runtime.main"
echo "2. Open web UI: http://localhost:8000/webui/index.html"
echo "3. Or use CLI: ./cli/agentctl.py prompt 'your command'"
echo ""
echo "For more information, see README.md"
echo ""
