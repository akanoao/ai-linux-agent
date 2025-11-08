#!/bin/bash

echo "============================================================"
echo "AI Linux Agent - Starting with Voice Features"
echo "============================================================"
echo ""
echo "Setting up environment for TTS (piper)..."

# Set up environment
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"

# Verify piper is available
if command -v piper &> /dev/null; then
    echo "✅ Piper TTS found: $(which piper)"
else
    echo "⚠️  Warning: Piper TTS not found in PATH"
fi

# Check faster-whisper
if python3 -c "import faster_whisper" 2>/dev/null; then
    echo "✅ faster-whisper (STT) installed"
else
    echo "⚠️  Warning: faster-whisper not installed"
fi

echo ""
echo "Starting server..."
echo "============================================================"
echo ""

# Start the server
python3 -m runtime.main
