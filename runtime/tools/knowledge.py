"""Knowledge base and RAG tools for Linux commands."""
from typing import Optional, List, Dict
import json


# Linux command knowledge base
LINUX_COMMANDS_KB = {
    "file_operations": {
        "ls": {
            "description": "List directory contents",
            "usage": "ls [OPTIONS] [FILE]",
            "common_options": ["-l (long format)", "-a (show hidden)", "-h (human readable)", "-R (recursive)"],
            "examples": ["ls -la", "ls -lh /home", "ls -R /var/log"]
        },
        "cp": {
            "description": "Copy files and directories",
            "usage": "cp [OPTIONS] SOURCE DEST",
            "common_options": ["-r (recursive)", "-i (interactive)", "-v (verbose)", "-p (preserve attributes)"],
            "examples": ["cp file.txt backup.txt", "cp -r /source /dest", "cp -v *.txt /backup/"]
        },
        "mv": {
            "description": "Move or rename files",
            "usage": "mv [OPTIONS] SOURCE DEST",
            "common_options": ["-i (interactive)", "-v (verbose)", "-n (no overwrite)"],
            "examples": ["mv old.txt new.txt", "mv file.txt /tmp/", "mv -i *.log /archive/"]
        },
        "rm": {
            "description": "Remove files or directories",
            "usage": "rm [OPTIONS] FILE",
            "common_options": ["-r (recursive)", "-f (force)", "-i (interactive)", "-v (verbose)"],
            "examples": ["rm file.txt", "rm -rf /tmp/old_dir", "rm -i *.bak"],
            "warning": "Use with caution! -rf can delete everything"
        },
        "mkdir": {
            "description": "Create directories",
            "usage": "mkdir [OPTIONS] DIRECTORY",
            "common_options": ["-p (create parent dirs)", "-v (verbose)", "-m (set permissions)"],
            "examples": ["mkdir new_folder", "mkdir -p /path/to/nested/dir", "mkdir -m 755 public_dir"]
        },
        "touch": {
            "description": "Create empty file or update timestamp",
            "usage": "touch [OPTIONS] FILE",
            "examples": ["touch newfile.txt", "touch -t 202301011200 file.txt"]
        },
        "find": {
            "description": "Search for files in directory hierarchy",
            "usage": "find [PATH] [OPTIONS]",
            "common_options": ["-name (by name)", "-type (f/d)", "-mtime (modified time)", "-size"],
            "examples": ["find . -name '*.py'", "find /home -type f -mtime -7", "find . -size +100M"]
        },
        "grep": {
            "description": "Search text patterns in files",
            "usage": "grep [OPTIONS] PATTERN [FILE]",
            "common_options": ["-r (recursive)", "-i (ignore case)", "-n (line numbers)", "-v (invert)"],
            "examples": ["grep 'error' log.txt", "grep -r 'TODO' .", "grep -in 'pattern' file.txt"]
        }
    },
    "system_info": {
        "df": {
            "description": "Display disk space usage",
            "usage": "df [OPTIONS]",
            "common_options": ["-h (human readable)", "-T (filesystem type)", "-i (inodes)"],
            "examples": ["df -h", "df -T", "df -h /home"]
        },
        "du": {
            "description": "Estimate file/directory space usage",
            "usage": "du [OPTIONS] [FILE]",
            "common_options": ["-h (human readable)", "-s (summary)", "-a (all files)"],
            "examples": ["du -sh /home/user", "du -h --max-depth=1", "du -ah | sort -h"]
        },
        "top": {
            "description": "Display running processes",
            "usage": "top [OPTIONS]",
            "common_options": ["-u (user)", "-p (PID)", "-d (delay)"],
            "examples": ["top", "top -u username", "top -p 1234"]
        },
        "ps": {
            "description": "Report process status",
            "usage": "ps [OPTIONS]",
            "common_options": ["aux (all processes)", "-ef (full format)", "-u (by user)"],
            "examples": ["ps aux", "ps -ef | grep python", "ps -u username"]
        },
        "free": {
            "description": "Display memory usage",
            "usage": "free [OPTIONS]",
            "common_options": ["-h (human readable)", "-m (MB)", "-g (GB)"],
            "examples": ["free -h", "free -m", "free -g"]
        },
        "uname": {
            "description": "Print system information",
            "usage": "uname [OPTIONS]",
            "common_options": ["-a (all)", "-r (kernel)", "-m (machine)"],
            "examples": ["uname -a", "uname -r", "uname -m"]
        }
    },
    "networking": {
        "ping": {
            "description": "Test network connectivity",
            "usage": "ping [OPTIONS] HOST",
            "common_options": ["-c (count)", "-i (interval)", "-W (timeout)"],
            "examples": ["ping google.com", "ping -c 4 8.8.8.8", "ping -i 2 localhost"]
        },
        "curl": {
            "description": "Transfer data from/to server",
            "usage": "curl [OPTIONS] URL",
            "common_options": ["-O (save file)", "-I (headers only)", "-X (method)", "-d (data)"],
            "examples": ["curl https://example.com", "curl -O https://example.com/file.zip", "curl -X POST -d 'data' url"]
        },
        "wget": {
            "description": "Download files from web",
            "usage": "wget [OPTIONS] URL",
            "common_options": ["-O (output file)", "-c (continue)", "-r (recursive)"],
            "examples": ["wget https://example.com/file.zip", "wget -c url", "wget -r -np url"]
        },
        "netstat": {
            "description": "Network statistics",
            "usage": "netstat [OPTIONS]",
            "common_options": ["-tuln (listening ports)", "-r (routing table)", "-s (statistics)"],
            "examples": ["netstat -tuln", "netstat -r", "netstat -an | grep LISTEN"]
        },
        "ss": {
            "description": "Socket statistics (modern netstat)",
            "usage": "ss [OPTIONS]",
            "common_options": ["-tuln (listening)", "-s (summary)", "-p (process)"],
            "examples": ["ss -tuln", "ss -s", "ss -tulnp"]
        }
    },
    "package_management": {
        "apt": {
            "description": "Package manager for Debian/Ubuntu",
            "usage": "apt [COMMAND] [OPTIONS]",
            "commands": ["update", "upgrade", "install", "remove", "search", "show"],
            "examples": ["sudo apt update", "sudo apt install package", "apt search keyword", "sudo apt remove package"],
            "requires_sudo": ["update", "upgrade", "install", "remove"]
        },
        "dnf": {
            "description": "Package manager for Fedora/RHEL",
            "usage": "dnf [COMMAND] [OPTIONS]",
            "commands": ["update", "upgrade", "install", "remove", "search", "info"],
            "examples": ["sudo dnf update", "sudo dnf install package", "dnf search keyword"],
            "requires_sudo": ["update", "upgrade", "install", "remove"]
        },
        "snap": {
            "description": "Universal package manager",
            "usage": "snap [COMMAND] [OPTIONS]",
            "commands": ["install", "remove", "list", "find", "refresh"],
            "examples": ["sudo snap install package", "snap list", "snap find keyword"]
        }
    },
    "text_processing": {
        "cat": {
            "description": "Concatenate and display files",
            "usage": "cat [OPTIONS] FILE",
            "examples": ["cat file.txt", "cat file1.txt file2.txt", "cat -n file.txt"]
        },
        "head": {
            "description": "Output first part of files",
            "usage": "head [OPTIONS] FILE",
            "common_options": ["-n (number of lines)", "-c (bytes)"],
            "examples": ["head file.txt", "head -n 20 file.txt", "head -c 100 file.txt"]
        },
        "tail": {
            "description": "Output last part of files",
            "usage": "tail [OPTIONS] FILE",
            "common_options": ["-n (lines)", "-f (follow)", "-F (follow with retry)"],
            "examples": ["tail file.txt", "tail -n 50 file.txt", "tail -f /var/log/syslog"]
        },
        "sed": {
            "description": "Stream editor for text manipulation",
            "usage": "sed [OPTIONS] 'COMMAND' FILE",
            "examples": ["sed 's/old/new/g' file.txt", "sed -i 's/old/new/g' file.txt", "sed -n '10,20p' file.txt"]
        },
        "awk": {
            "description": "Pattern scanning and processing",
            "usage": "awk 'PATTERN {ACTION}' FILE",
            "examples": ["awk '{print $1}' file.txt", "awk -F: '{print $1}' /etc/passwd", "awk 'NR==10' file.txt"]
        }
    },
    "permissions": {
        "chmod": {
            "description": "Change file permissions",
            "usage": "chmod [OPTIONS] MODE FILE",
            "examples": ["chmod 755 script.sh", "chmod +x script.sh", "chmod -R 644 /path/"],
            "modes": ["755 (rwxr-xr-x)", "644 (rw-r--r--)", "600 (rw-------)", "777 (rwxrwxrwx)"]
        },
        "chown": {
            "description": "Change file owner and group",
            "usage": "chown [OPTIONS] OWNER[:GROUP] FILE",
            "examples": ["sudo chown user file.txt", "sudo chown user:group file.txt", "sudo chown -R user:group /path/"],
            "requires_sudo": True
        }
    },
    "compression": {
        "tar": {
            "description": "Archive files",
            "usage": "tar [OPTIONS] FILE",
            "common_options": ["-c (create)", "-x (extract)", "-v (verbose)", "-f (file)", "-z (gzip)", "-j (bzip2)"],
            "examples": ["tar -czf archive.tar.gz /path/", "tar -xzf archive.tar.gz", "tar -tvf archive.tar"]
        },
        "zip": {
            "description": "Package and compress files",
            "usage": "zip [OPTIONS] ZIPFILE FILES",
            "examples": ["zip archive.zip file.txt", "zip -r archive.zip /path/", "unzip archive.zip"]
        },
        "gzip": {
            "description": "Compress files",
            "usage": "gzip [OPTIONS] FILE",
            "examples": ["gzip file.txt", "gzip -d file.txt.gz", "gzip -k file.txt"]
        }
    }
}


def query_linux_commands(query: str, category: Optional[str] = None) -> str:
    """
    Query the Linux command knowledge base.
    
    Search for Linux commands, their usage, options, and examples based on
    a natural language query or command name.
    
    Args:
        query: Search query (command name, keyword, or description)
        category: Optional category filter (file_operations, system_info, networking, 
                 package_management, text_processing, permissions, compression)
    
    Returns:
        Formatted information about matching commands
        
    Examples:
        - query="ls" -> Returns detailed info about ls command
        - query="copy files" -> Returns info about cp command
        - query="disk space", category="system_info" -> Returns df and du commands
    """
    query_lower = query.lower()
    results = []
    
    # Determine which categories to search
    categories_to_search = {}
    if category and category in LINUX_COMMANDS_KB:
        categories_to_search[category] = LINUX_COMMANDS_KB[category]
    else:
        categories_to_search = LINUX_COMMANDS_KB
    
    # Search through commands
    for cat_name, commands in categories_to_search.items():
        for cmd_name, cmd_info in commands.items():
            # Check if query matches command name or description
            if (query_lower in cmd_name.lower() or 
                query_lower in cmd_info.get("description", "").lower() or
                cmd_name.lower() in query_lower):
                
                result = f"\n{'='*60}\n"
                result += f"Command: {cmd_name}\n"
                result += f"Category: {cat_name}\n"
                result += f"{'='*60}\n"
                result += f"Description: {cmd_info['description']}\n"
                result += f"Usage: {cmd_info['usage']}\n"
                
                if "common_options" in cmd_info:
                    result += f"\nCommon Options:\n"
                    for opt in cmd_info["common_options"]:
                        result += f"  • {opt}\n"
                
                if "commands" in cmd_info:
                    result += f"\nSubcommands: {', '.join(cmd_info['commands'])}\n"
                
                if "examples" in cmd_info:
                    result += f"\nExamples:\n"
                    for ex in cmd_info["examples"]:
                        result += f"  $ {ex}\n"
                
                if "modes" in cmd_info:
                    result += f"\nCommon Modes:\n"
                    for mode in cmd_info["modes"]:
                        result += f"  • {mode}\n"
                
                if "warning" in cmd_info:
                    result += f"\n⚠️  WARNING: {cmd_info['warning']}\n"
                
                if "requires_sudo" in cmd_info:
                    if isinstance(cmd_info["requires_sudo"], bool) and cmd_info["requires_sudo"]:
                        result += f"\n🔒 Requires sudo privileges\n"
                    elif isinstance(cmd_info["requires_sudo"], list):
                        result += f"\n🔒 Requires sudo for: {', '.join(cmd_info['requires_sudo'])}\n"
                
                results.append(result)
    
    if not results:
        # Provide helpful suggestions
        available_categories = list(LINUX_COMMANDS_KB.keys())
        return (f"No commands found matching '{query}'.\n\n"
                f"Available categories: {', '.join(available_categories)}\n"
                f"Try searching for specific command names like 'ls', 'grep', 'find', etc.\n"
                f"Or use category filter to browse commands.")
    
    output = f"Found {len(results)} command(s) matching '{query}':\n"
    output += "\n".join(results)
    
    return output


def list_command_categories() -> str:
    """
    List all available command categories in the knowledge base.
    
    Returns:
        List of categories with command counts
    """
    result = "Linux Command Knowledge Base Categories:\n"
    result += "=" * 60 + "\n\n"
    
    for category, commands in LINUX_COMMANDS_KB.items():
        cmd_list = list(commands.keys())
        result += f"📁 {category.replace('_', ' ').title()}\n"
        result += f"   Commands ({len(cmd_list)}): {', '.join(cmd_list)}\n\n"
    
    total_commands = sum(len(cmds) for cmds in LINUX_COMMANDS_KB.values())
    result += f"\nTotal: {total_commands} commands across {len(LINUX_COMMANDS_KB)} categories\n"
    
    return result


def get_command_examples(command: str) -> str:
    """
    Get practical examples for a specific Linux command.
    
    Args:
        command: Command name (e.g., 'ls', 'grep', 'find')
    
    Returns:
        Examples and use cases for the command
    """
    command_lower = command.lower()
    
    # Search for the command
    for category, commands in LINUX_COMMANDS_KB.items():
        if command_lower in commands:
            cmd_info = commands[command_lower]
            
            result = f"Examples for '{command}' command:\n"
            result += "=" * 60 + "\n"
            result += f"{cmd_info['description']}\n\n"
            
            if "examples" in cmd_info:
                result += "Common Usage:\n"
                for i, example in enumerate(cmd_info["examples"], 1):
                    result += f"{i}. $ {example}\n"
            
            if "common_options" in cmd_info:
                result += f"\nUseful Options:\n"
                for opt in cmd_info["common_options"]:
                    result += f"  • {opt}\n"
            
            return result
    
    return f"Command '{command}' not found in knowledge base. Try 'list_command_categories' to see available commands."
