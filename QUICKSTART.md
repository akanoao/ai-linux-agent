# 🚀 Quick Start Guide

Get your AI Linux Agent up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.10+)
python3 --version

# Check if Ollama is installed
ollama --version
```

## Step 1: Install Ollama (if not installed)

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

## Step 2: Pull the LLM Model

```bash
# This downloads a 1.5GB model
ollama pull qwen2.5:1.5b
```

## Step 3: Set Up the Agent

```bash
# Navigate to the project directory
cd ~/CascadeProjects/ai-linux-agent

# Run the setup script
chmod +x setup.sh
./setup.sh
```

The setup script will:
- ✓ Check Python version
- ✓ Verify Ollama installation
- ✓ Install Python dependencies
- ✓ Set up the CLI
- ✓ Create database directory
- ✓ Optionally configure systemd service

## Step 4: Start the Agent

```bash
python3 -m runtime.main
```

You should see:
```
========================================
AI Linux Agent - Starting Server
========================================

Server will be available at: http://localhost:8000
API documentation: http://localhost:8000/docs
```

## Step 5: Test It Out!

### Option A: Web UI (Recommended for first-time users)

1. Open your browser to: `http://localhost:8000/webui/index.html`
2. Type a command like: "list files in my home directory"
3. Click "Execute"

### Option B: CLI

```bash
# Open a new terminal
cd ~/CascadeProjects/ai-linux-agent

# Send a command
./cli/agentctl.py prompt "what's my system information?"

# View history
./cli/agentctl.py history

# Check status
./cli/agentctl.py status
```

### Option C: API

```bash
curl -X POST http://localhost:8000/prompt \
  -H "Content-Type: application/json" \
  -d '{"prompt": "list files in /tmp", "allow_sudo": false}'
```

## Example Commands to Try

### File Operations
```bash
./cli/agentctl.py prompt "create a file called test.txt with 'Hello AI Agent'"
./cli/agentctl.py prompt "read the file test.txt"
./cli/agentctl.py prompt "search for all .py files in the current directory"
```

### System Information
```bash
./cli/agentctl.py prompt "what's my system information?"
./cli/agentctl.py prompt "show me disk usage"
./cli/agentctl.py prompt "what processes are running?"
```

### Browser
```bash
./cli/agentctl.py prompt "open github.com"
./cli/agentctl.py prompt "search the web for Linux tutorials"
```

### Package Management (requires --sudo)
```bash
./cli/agentctl.py prompt "is docker installed?" --sudo
./cli/agentctl.py prompt "search for packages related to vim" --sudo
```

## Troubleshooting

### "Cannot connect to Ollama"

Make sure Ollama is running:
```bash
# Check if running
curl http://localhost:11434/api/tags

# If not, start it
ollama serve
```

### "Model not found"

Pull the model:
```bash
ollama pull qwen2.5:1.5b
```

### "Port 8000 already in use"

Find and kill the process:
```bash
sudo lsof -i :8000
# Then kill the PID shown
```

Or change the port in `runtime/main.py`

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Explore the API docs** at http://localhost:8000/docs
3. **Set up autostart** with systemd (covered in README.md)
4. **Customize the system prompt** in `runtime/llm/prompts.py`

## Getting Help

- Check logs: `journalctl --user -u ai-agent.service -f` (if using systemd)
- View task history: `./cli/agentctl.py history`
- Check database: `sqlite3 ~/.ai-agent/history.db`

## Safety Reminder

⚠️ The agent has safety features enabled by default:
- Protected system directories require `--sudo` flag
- Dangerous commands are blocked
- All actions are logged to the database

Always review what the agent plans to do before allowing sudo operations!

---

**Enjoy your AI Linux Agent! 🤖**
