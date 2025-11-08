#!/bin/bash

# Quick start script for AI Linux Agent

echo "🤖 Starting AI Linux Agent..."
echo ""

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "⚠️  Warning: Ollama is not running"
    echo "Start it with: ollama serve"
    echo ""
fi

# Start the server
python3 -m runtime.main
