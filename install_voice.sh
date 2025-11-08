#!/bin/bash

echo "============================================================"
echo "Installing Voice Features for AI Linux Agent"
echo "============================================================"
echo ""

# Check if faster-whisper is installed
echo "Checking faster-whisper (Speech-to-Text)..."
if pip3 show faster-whisper &> /dev/null; then
    echo "✅ faster-whisper is already installed"
else
    echo "📦 Installing faster-whisper..."
    pip3 install faster-whisper
fi

echo ""
echo "Installing piper (Text-to-Speech)..."
echo ""

# Create temp directory
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

# Detect architecture
ARCH=$(uname -m)
if [ "$ARCH" = "x86_64" ]; then
    PIPER_ARCH="amd64"
elif [ "$ARCH" = "aarch64" ]; then
    PIPER_ARCH="arm64"
else
    echo "❌ Unsupported architecture: $ARCH"
    exit 1
fi

# Download piper
echo "📥 Downloading piper for $PIPER_ARCH..."
PIPER_VERSION="1.2.0"
PIPER_URL="https://github.com/rhasspy/piper/releases/download/v${PIPER_VERSION}/piper_${PIPER_ARCH}.tar.gz"

if ! wget -q "$PIPER_URL"; then
    echo "❌ Failed to download piper"
    exit 1
fi

# Extract
echo "📦 Extracting piper..."
tar -xzf "piper_${PIPER_ARCH}.tar.gz"

# Install to user's local bin
LOCAL_BIN="$HOME/.local/bin"
LOCAL_LIB="$HOME/.local/lib"
mkdir -p "$LOCAL_BIN"
mkdir -p "$LOCAL_LIB"

echo "📂 Installing piper to $LOCAL_BIN..."
cp piper/piper "$LOCAL_BIN/"
chmod +x "$LOCAL_BIN/piper"

# Copy shared libraries
echo "📚 Installing shared libraries to $LOCAL_LIB..."
cp piper/*.so* "$LOCAL_LIB/" 2>/dev/null || true
cp piper/lib/*.so* "$LOCAL_LIB/" 2>/dev/null || true

# Download a voice model
echo ""
echo "📥 Downloading default voice model (en_US-lessac-medium)..."
VOICE_DIR="$HOME/.local/share/piper/voices"
mkdir -p "$VOICE_DIR"

VOICE_URL="https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx"
VOICE_CONFIG_URL="https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json"

wget -q -O "$VOICE_DIR/en_US-lessac-medium.onnx" "$VOICE_URL"
wget -q -O "$VOICE_DIR/en_US-lessac-medium.onnx.json" "$VOICE_CONFIG_URL"

# Cleanup
cd - > /dev/null
rm -rf "$TEMP_DIR"

echo ""
echo "============================================================"
echo "✅ Voice Features Installation Complete!"
echo "============================================================"
echo ""
echo "Installed:"
echo "  ✅ faster-whisper (Speech-to-Text)"
echo "  ✅ piper ($LOCAL_BIN/piper)"
echo "  ✅ Voice model: en_US-lessac-medium"
echo ""
echo "Make sure these are in your environment:"
echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
echo "  export LD_LIBRARY_PATH=\"\$HOME/.local/lib:\$LD_LIBRARY_PATH\""
echo ""
echo "Test piper with:"
echo "  export LD_LIBRARY_PATH=\"\$HOME/.local/lib:\$LD_LIBRARY_PATH\""
echo "  echo 'Hello, I am your AI assistant' | piper --model $VOICE_DIR/en_US-lessac-medium.onnx --output_file test.wav"
echo ""
