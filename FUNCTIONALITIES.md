# 🎯 AI Linux Agent - Complete Functionalities Guide

## ✅ Status Check
Your agent is **RUNNING** with:
- ✓ Server: http://localhost:8000
- ✓ Ollama: Connected
- ✓ Model: qwen2.5:1.5b-instruct
- ✓ Database: Active

---

## 🛠️ Available Tools (20+)

### 📁 File Operations
| Tool | Description | Example |
|------|-------------|---------|
| `create_file` | Create a new file | "create a file test.txt with hello world" |
| `read_file` | Read file contents | "read the file ~/.bashrc" |
| `search_files` | Search for files | "search for all .py files in /tmp" |
| `list_directory` | List directory contents | "list files in my downloads folder" |
| `delete_file` | Delete a file | "delete the file test.txt" |

### 💻 System Operations
| Tool | Description | Example |
|------|-------------|---------|
| `open_app` | Launch applications | "open firefox" |
| `get_processes` | List running processes | "show me running processes" |
| `kill_process` | Terminate a process | "kill process 1234" (requires --sudo) |
| `get_system_info` | Get system details | "what is my system information?" |
| `get_disk_usage` | Check disk space | "show me disk usage" |

### 📦 Package Management
| Tool | Description | Example |
|------|-------------|---------|
| `install_pkg` | Install packages | "install htop" (requires --sudo) |
| `check_pkg_installed` | Check if installed | "is docker installed?" |
| `search_pkg` | Search packages | "search for packages related to vim" |
| `update_pkg_list` | Update package lists | "update package list" (requires --sudo) |

**Supported Package Managers:** apt, dnf, pacman, yum

### 🌐 Browser Operations
| Tool | Description | Example |
|------|-------------|---------|
| `open_url` | Open URLs | "open github.com" |
| `search_web` | Web search | "search the web for Linux tutorials" |

### 🖥️ Shell Operations
| Tool | Description | Example |
|------|-------------|---------|
| `run_command_readonly` | Execute safe commands | "run command 'ls -la /tmp'" |
| `get_environment_variable` | Get env variables | "what is my PATH variable?" |
| `get_current_directory` | Get current dir | "what is the current directory?" |

---

## 🎮 How to Use

### Method 1: Web UI (Visual & Interactive)

**URL:** http://localhost:8000/webui/index.html

**Features:**
- ✅ Live status indicator
- ✅ Input box with sudo checkbox
- ✅ Real-time execution log
- ✅ Task history browser
- ✅ Beautiful dark theme

**Example Workflow:**
1. Type: "list files in my home directory"
2. Click "Execute"
3. Watch the agent plan and execute
4. See results and execution log

### Method 2: CLI (Fast & Scriptable)

**Commands:**
```bash
# Check status
./cli/agentctl.py status

# Send a prompt
./cli/agentctl.py prompt "your command here"

# With sudo permission
./cli/agentctl.py prompt "install vim" --sudo

# View history
./cli/agentctl.py history

# View specific task
./cli/agentctl.py task 5

# List tools
./cli/agentctl.py tools
```

### Method 3: API (Programmatic)

**Base URL:** http://localhost:8000

**Key Endpoints:**

```bash
# Send a prompt
curl -X POST http://localhost:8000/prompt \
  -H "Content-Type: application/json" \
  -d '{"prompt": "list files in /tmp", "allow_sudo": false}'

# Get history
curl http://localhost:8000/history?limit=10

# Check health
curl http://localhost:8000/health

# Get task details
curl http://localhost:8000/task/1

# List tools
curl http://localhost:8000/tools
```

**API Documentation:** http://localhost:8000/docs

---

## 💡 Example Use Cases

### 1. File Management
```bash
./cli/agentctl.py prompt "create a backup folder in my home directory"
./cli/agentctl.py prompt "search for all log files in /var/log"
./cli/agentctl.py prompt "read the first 10 lines of /etc/hosts"
```

### 2. System Monitoring
```bash
./cli/agentctl.py prompt "what's my system information?"
./cli/agentctl.py prompt "show me disk usage for all partitions"
./cli/agentctl.py prompt "list all python processes"
```

### 3. Development Tasks
```bash
./cli/agentctl.py prompt "search for all Python files in my projects folder"
./cli/agentctl.py prompt "open VS Code with my current project"
./cli/agentctl.py prompt "what's my current directory?"
```

### 4. Package Management
```bash
./cli/agentctl.py prompt "is git installed?" --sudo
./cli/agentctl.py prompt "search for text editors" --sudo
./cli/agentctl.py prompt "install curl" --sudo
```

### 5. Web Browsing
```bash
./cli/agentctl.py prompt "open stackoverflow.com"
./cli/agentctl.py prompt "search the web for Python tutorials"
```

---

## 🔒 Safety Features

### Protected Operations
- ❌ Cannot modify `/etc`, `/var`, `/usr` without `--sudo`
- ❌ Dangerous commands blocked (rm -rf /, dd, mkfs, etc.)
- ❌ No arbitrary bash -c execution
- ❌ Fork bombs and malicious patterns blocked

### Sudo Requirements
These operations require `--sudo` flag:
- Installing/removing packages
- Killing processes
- Modifying system directories
- System configuration changes

### Logging
All actions are logged to: `~/.ai-agent/history.db`

---

## 🧪 Test Commands

### Quick Tests (No Sudo)
```bash
# File operations
./cli/agentctl.py prompt "create a file test.txt with 'Hello AI'"
./cli/agentctl.py prompt "read the file test.txt"
./cli/agentctl.py prompt "delete the file test.txt"

# System info
./cli/agentctl.py prompt "what is my system information?"
./cli/agentctl.py prompt "show me disk usage"

# Browser
./cli/agentctl.py prompt "open google.com"

# Shell
./cli/agentctl.py prompt "what is my HOME variable?"
```

### Advanced Tests (With Sudo)
```bash
# Package management
./cli/agentctl.py prompt "is htop installed?" --sudo
./cli/agentctl.py prompt "search for packages related to network" --sudo

# Process management
./cli/agentctl.py prompt "show me all processes" --sudo
```

---

## 📊 Monitoring & History

### View Task History
```bash
# CLI
./cli/agentctl.py history --limit 20

# Web UI
# Go to http://localhost:8000/webui/index.html
# Scroll to "Recent Tasks" section

# API
curl http://localhost:8000/history?limit=20
```

### View Specific Task
```bash
./cli/agentctl.py task 5
```

### Database Location
```
~/.ai-agent/history.db
```

Query directly:
```bash
sqlite3 ~/.ai-agent/history.db "SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10;"
```

---

## 🎯 Pro Tips

1. **Natural Language**: Use natural language, the agent understands context
   - ✅ "list files in my home directory"
   - ✅ "what's my system info?"
   - ✅ "open firefox with google.com"

2. **Chaining**: The agent can handle multi-step tasks
   - "create a folder called backup, then list its contents"

3. **Verification**: The agent verifies actions after execution
   - It will check if files were created, apps opened, etc.

4. **History**: Review past tasks to learn what works
   - `./cli/agentctl.py history`

5. **Sudo Awareness**: Always use `--sudo` for privileged operations
   - Package installation
   - System modifications

---

## 🔧 Troubleshooting

### "Error communicating with LLM"
**Fix:** Restart the server after the model name fix
```bash
# Stop server (Ctrl+C in server terminal)
# Start again
python3 -m runtime.main
```

### "Tool not found"
**Fix:** Tools are registered when agent processes first request
- Try sending any prompt first
- Then check tools: `./cli/agentctl.py tools`

### "Permission denied"
**Fix:** Add `--sudo` flag
```bash
./cli/agentctl.py prompt "install vim" --sudo
```

### Server not responding
**Fix:** Check if server is running
```bash
curl http://localhost:8000/health
```

---

## 📚 Additional Resources

- **Full Documentation**: `README.md`
- **Quick Start**: `QUICKSTART.md`
- **API Docs**: http://localhost:8000/docs
- **Project Summary**: `PROJECT_SUMMARY.md`

---

**🚀 You're all set! Start with the Web UI or try the example commands above.**
