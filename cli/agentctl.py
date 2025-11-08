#!/usr/bin/env python3
"""CLI for interacting with the AI agent."""
import typer
import requests
import json
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
import sys


app = typer.Typer(
    name="agentctl",
    help="AI Linux Agent CLI - Control your AI agent from the command line"
)
console = Console()

# Default server URL
SERVER_URL = "http://localhost:8000"


def check_server():
    """Check if the server is running."""
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


@app.command()
def prompt(
    text: str = typer.Argument(..., help="The prompt to send to the agent"),
    sudo: bool = typer.Option(False, "--sudo", help="Allow sudo operations")
):
    """
    Send a text prompt to the agent.
    
    Example:
        agentctl prompt "list files in my home directory"
    """
    if not check_server():
        console.print("[red]Error: Agent server is not running[/red]")
        console.print("Start it with: python -m runtime.main")
        sys.exit(1)
    
    console.print(f"[cyan]Processing:[/cyan] {text}")
    console.print()
    
    try:
        response = requests.post(
            f"{SERVER_URL}/prompt",
            json={"prompt": text, "allow_sudo": sudo},
            timeout=120
        )
        response.raise_for_status()
        
        result = response.json()
        
        # Display response
        console.print(Panel(
            result["response"],
            title="Agent Response",
            border_style="green" if result["success"] else "red"
        ))
        
        # Display execution log if available
        if result.get("execution_log"):
            console.print("\n[cyan]Execution Log:[/cyan]")
            for i, log_entry in enumerate(result["execution_log"], 1):
                console.print(f"\n{i}. Tool: [yellow]{log_entry['tool']}[/yellow]")
                console.print(f"   Arguments: {log_entry['arguments']}")
                console.print(f"   Result: {log_entry['result'][:200]}...")
        
        console.print(f"\n[dim]Completed in {result['iterations']} iterations[/dim]")
        
    except requests.exceptions.Timeout:
        console.print("[red]Error: Request timed out[/red]")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@app.command()
def history(
    limit: int = typer.Option(10, "--limit", "-n", help="Number of tasks to show")
):
    """
    Show task history.
    
    Example:
        agentctl history --limit 20
    """
    if not check_server():
        console.print("[red]Error: Agent server is not running[/red]")
        sys.exit(1)
    
    try:
        response = requests.get(f"{SERVER_URL}/history?limit={limit}")
        response.raise_for_status()
        
        tasks = response.json()
        
        if not tasks:
            console.print("[yellow]No task history found[/yellow]")
            return
        
        # Create table
        table = Table(title="Task History")
        table.add_column("ID", style="cyan")
        table.add_column("Prompt", style="white")
        table.add_column("Status", style="green")
        table.add_column("Created", style="dim")
        
        for task in tasks:
            prompt = task["prompt"][:50] + "..." if len(task["prompt"]) > 50 else task["prompt"]
            status_color = {
                "completed": "green",
                "running": "yellow",
                "error": "red",
                "incomplete": "orange"
            }.get(task["status"], "white")
            
            table.add_row(
                str(task["id"]),
                prompt,
                f"[{status_color}]{task['status']}[/{status_color}]",
                task["created_at"]
            )
        
        console.print(table)
        
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@app.command()
def task(
    task_id: int = typer.Argument(..., help="Task ID to view")
):
    """
    Show detailed information about a specific task.
    
    Example:
        agentctl task 5
    """
    if not check_server():
        console.print("[red]Error: Agent server is not running[/red]")
        sys.exit(1)
    
    try:
        response = requests.get(f"{SERVER_URL}/task/{task_id}")
        response.raise_for_status()
        
        task = response.json()
        
        # Display task info
        console.print(Panel(
            f"[cyan]Prompt:[/cyan] {task['prompt']}\n\n"
            f"[cyan]Response:[/cyan] {task.get('response', 'N/A')}\n\n"
            f"[cyan]Status:[/cyan] {task['status']}\n"
            f"[cyan]Created:[/cyan] {task['created_at']}",
            title=f"Task #{task_id}",
            border_style="blue"
        ))
        
        # Display tool calls
        if task.get("tool_calls"):
            console.print("\n[cyan]Tool Calls:[/cyan]")
            for i, call in enumerate(task["tool_calls"], 1):
                console.print(f"\n{i}. [yellow]{call['tool_name']}[/yellow]")
                console.print(f"   Arguments: {call['arguments']}")
                console.print(f"   Result: {call['result'][:200]}...")
                console.print(f"   Status: {call['status']}")
        
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@app.command()
def status():
    """
    Check agent server status.
    
    Example:
        agentctl status
    """
    try:
        response = requests.get(f"{SERVER_URL}/health", timeout=2)
        response.raise_for_status()
        
        health = response.json()
        
        status_color = "green" if health["status"] == "healthy" else "yellow"
        
        console.print(Panel(
            f"[cyan]Status:[/cyan] [{status_color}]{health['status']}[/{status_color}]\n"
            f"[cyan]LLM Connected:[/cyan] {'✓' if health['llm_connected'] else '✗'}\n"
            f"[cyan]Database Connected:[/cyan] {'✓' if health['database_connected'] else '✗'}",
            title="Agent Status",
            border_style=status_color
        ))
        
    except requests.exceptions.RequestException:
        console.print("[red]Agent server is not running[/red]")
        console.print("Start it with: python -m runtime.main")
        sys.exit(1)


@app.command()
def tools():
    """
    List available tools.
    
    Example:
        agentctl tools
    """
    if not check_server():
        console.print("[red]Error: Agent server is not running[/red]")
        sys.exit(1)
    
    try:
        response = requests.get(f"{SERVER_URL}/tools")
        response.raise_for_status()
        
        data = response.json()
        
        console.print(f"\n[cyan]Available Tools ({data['count']}):[/cyan]\n")
        for tool in data["tools"]:
            console.print(f"  • {tool}")
        
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@app.command()
def speak(
    text: str = typer.Argument(..., help="Text to speak")
):
    """
    Speak text using TTS.
    
    Example:
        agentctl speak "Hello, world!"
    """
    # TODO: Implement TTS with piper
    console.print("[yellow]TTS not yet implemented[/yellow]")


@app.command()
def stop():
    """
    Stop the agent server.
    
    Example:
        agentctl stop
    """
    console.print("[yellow]Server stop not implemented via CLI[/yellow]")
    console.print("Use Ctrl+C in the server terminal or: pkill -f 'python -m runtime.main'")


if __name__ == "__main__":
    app()
