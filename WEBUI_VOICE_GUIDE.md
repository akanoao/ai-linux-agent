# 🎤 Web UI Voice Integration Guide

## ✅ Voice Features Now Integrated!

The Web UI now has full voice input support with visual feedback.

---

## 🚀 How to Use Voice in Web UI

### **Step 1: Start Server with Voice Support**

```bash
./start_with_voice.sh
```

This sets up the required environment variables for TTS/STT.

### **Step 2: Open Web UI**

Open your browser and go to:
```
http://localhost:8000/
```

### **Step 3: Use Voice Input**

1. **Click the 🎤 Voice button**
   - Browser will ask for microphone permission (allow it)
   - Button turns red with ⏹️ Stop icon
   - Pulsing animation indicates recording

2. **Speak your command**
   - Example: "List files in my home directory"
   - Example: "What is my system information?"
   - Example: "Create a file called test.txt with hello world"

3. **Click ⏹️ Stop when done**
   - Audio is sent to server for transcription
   - Shows "🎤 Transcribing audio..." message
   - Transcribed text appears in the input box
   - Agent processes the command automatically
   - Results displayed as normal

---

## 🎯 Features

### ✅ **Visual Feedback**
- 🎤 Voice button (idle state)
- ⏹️ Stop button (recording state)
- Red pulsing animation while recording
- Loading spinner during transcription
- Transcribed text preview

### ✅ **Audio Processing**
- Browser-based audio recording (WebRTC)
- Automatic format conversion (webm → wav)
- Server-side transcription (faster-whisper)
- Integrated with agent processing

### ✅ **Error Handling**
- Microphone permission checks
- Clear error messages
- Graceful fallback

---

## 🧪 Test It Out

### **Example Voice Commands:**

1. **File Operations:**
   - "Create a file test dot text with hello world"
   - "List all files in my home directory"
   - "Read the file test dot text"

2. **System Info:**
   - "What is my system information"
   - "Show me disk usage"
   - "What processes are running"

3. **Browser:**
   - "Open google dot com"
   - "Open firefox"

---

## 🔧 Technical Details

### **Frontend (Web UI):**
- **Recording:** MediaRecorder API (WebRTC)
- **Format:** audio/webm
- **Upload:** FormData multipart/form-data
- **Endpoint:** POST `/voice`

### **Backend (Server):**
- **STT Engine:** faster-whisper (tiny model)
- **Input:** Audio file (webm, wav, mp3, etc.)
- **Output:** Transcribed text + agent response
- **Processing:** Automatic agent task execution

### **Flow:**
```
User clicks 🎤 
→ Browser records audio 
→ User clicks ⏹️ 
→ Audio sent to /voice endpoint 
→ Server transcribes with faster-whisper 
→ Agent processes transcribed text 
→ Results displayed in UI
```

---

## ⚠️ Requirements

### **Browser:**
- Modern browser with MediaRecorder API support
- Chrome, Firefox, Edge (all recent versions)
- HTTPS or localhost (required for microphone access)

### **Server:**
- faster-whisper installed ✅
- Server started with `start_with_voice.sh` ✅
- Microphone permission granted in browser

---

## 🐛 Troubleshooting

### **"Could not access microphone"**
- Check browser microphone permissions
- Ensure no other app is using the microphone
- Try refreshing the page

### **"Voice processing failed"**
- Check server logs for errors
- Verify faster-whisper is installed: `pip3 show faster-whisper`
- Ensure server was started with `start_with_voice.sh`

### **No transcription / empty text**
- Speak clearly and close to microphone
- Check audio levels in system settings
- Try recording for at least 2-3 seconds

### **Button stays disabled**
- Refresh the page
- Check browser console for JavaScript errors
- Verify server is running: `http://localhost:8000/health`

---

## 📊 Comparison: CLI vs Web UI Voice

| Feature | CLI | Web UI |
|---------|-----|--------|
| Voice Input | ❌ Not available | ✅ Available |
| Visual Feedback | ❌ Text only | ✅ Animations, colors |
| Recording Control | ❌ N/A | ✅ Start/Stop button |
| Transcription Preview | ❌ No | ✅ Shows in input box |
| Ease of Use | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🎉 Summary

The Web UI now provides a complete voice-to-command experience:

1. ✅ Click 🎤 to start recording
2. ✅ Speak your command naturally
3. ✅ Click ⏹️ to stop
4. ✅ Watch transcription and execution
5. ✅ See results instantly

**No typing required!** 🎤→🤖→✅
