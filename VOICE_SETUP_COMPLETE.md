# ✅ Voice Features Installation Complete!

## 🎉 Successfully Installed

### ✅ Speech-to-Text (STT)
- **Package:** faster-whisper v1.2.1
- **Model:** distil-small.en (distilled model, better accuracy)
- **Status:** ✅ Working
- **Note:** Model downloads automatically on first use (~150MB)

### ✅ Text-to-Speech (TTS)
- **Package:** piper v1.2.0
- **Location:** `~/.local/bin/piper`
- **Voice Model:** en_US-lessac-medium
- **Dependencies:** espeak-ng (installed)
- **Status:** ✅ Working

---

## 🔧 Environment Setup Required

For the agent to use TTS, you need to set environment variables when starting the server:

```bash
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
python3 -m runtime.main
```

Or create a start script:

```bash
# Create start_with_voice.sh
cat > start_with_voice.sh << 'EOF'
#!/bin/bash
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
python3 -m runtime.main
EOF

chmod +x start_with_voice.sh
./start_with_voice.sh
```

---

## 🧪 Test Voice Features

### Test TTS (Text-to-Speech)
```bash
export PATH="$HOME/.local/bin:$PATH"
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
echo 'Hello, I am your AI assistant' | piper \
  --model ~/.local/share/piper/voices/en_US-lessac-medium.onnx \
  --output_file test.wav

# Play the audio
aplay test.wav  # or: paplay test.wav
```

### Test STT (Speech-to-Text)
The STT is integrated into the `/voice` API endpoint. You can test it by:
1. Recording audio
2. Sending it to the API endpoint

---

## 📁 Installed Files

```
~/.local/bin/piper                              # TTS executable
~/.local/lib/libpiper_*.so*                     # Shared libraries
~/.local/share/piper/voices/en_US-lessac-medium.onnx  # Voice model
~/.local/share/piper/voices/en_US-lessac-medium.onnx.json  # Model config
/usr/share/espeak-ng-data -> /usr/lib/x86_64-linux-gnu/espeak-ng-data  # Symlink
```

---

## 🎯 Using Voice in the Agent

### API Endpoint
```bash
# Send audio file for transcription and processing
curl -X POST http://localhost:8000/voice \
  -F "audio=@/tmp/test_tts.wav" \
  -F "allow_sudo=false"
```

### Python Code
```python
from runtime.speech.stt import SpeechToText
from runtime.speech.tts import TextToSpeech

# Speech to Text
stt = SpeechToText()
text = stt.transcribe("audio.wav")

# Text to Speech
tts = TextToSpeech()  # Auto-loads default voice model
tts.speak_text("Hello, I am your AI assistant")
```

---

## ⚠️ Important Notes

1. **Environment Variables:** The `LD_LIBRARY_PATH` must be set for piper to find its shared libraries
2. **Audio Playback:** Requires `aplay` or `paplay` for audio playback
3. **Voice Models:** Additional voice models can be downloaded from [Piper Voices](https://huggingface.co/rhasspy/piper-voices)
4. **Performance:** STT uses the "tiny" model for speed; larger models available for better accuracy

---

## 🚀 Next Steps

1. Start the server with environment variables set
2. Test the `/voice` endpoint with an audio file
3. Optionally download additional voice models for different languages/voices

---

## 🎯 Available Whisper Models

### **Distilled Models (Recommended - Better Accuracy, Faster)**

| Model | Size | Language | Quality | Speed |
|-------|------|----------|---------|-------|
| **distil-small.en** | ~150MB | English | ⭐⭐⭐⭐ | ⚡⚡⚡ |
| **distil-medium.en** | ~400MB | English | ⭐⭐⭐⭐⭐ | ⚡⚡ |
| distil-large-v2 | ~1.5GB | Multilingual | ⭐⭐⭐⭐⭐ | ⚡ |

### **Standard Models**

| Model | Size | Quality | Speed |
|-------|------|---------|-------|
| tiny | ~75MB | ⭐⭐ | ⚡⚡⚡⚡ |
| base | ~145MB | ⭐⭐⭐ | ⚡⚡⚡ |
| small | ~466MB | ⭐⭐⭐⭐ | ⚡⚡ |
| medium | ~1.5GB | ⭐⭐⭐⭐⭐ | ⚡ |
| large | ~3GB | ⭐⭐⭐⭐⭐ | ⚡ |

**Current Model:** `distil-small.en` (best balance of speed and accuracy for English)

### **Change Model**

To use a different model, edit `runtime/speech/stt.py`:

```python
def __init__(self, model_size: str = "distil-medium.en"):  # Change here
```

Or specify when creating the instance:

```python
from runtime.speech.stt import SpeechToText
stt = SpeechToText(model_size="distil-medium.en")
```

---

## 📚 Resources

- **Piper TTS:** https://github.com/rhasspy/piper
- **Faster Whisper:** https://github.com/guillaumekln/faster-whisper
- **Distilled Whisper Models:** https://huggingface.co/distil-whisper
- **Voice Models:** https://huggingface.co/rhasspy/piper-voices
- **espeak-ng:** https://github.com/espeak-ng/espeak-ng
