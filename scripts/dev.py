"""
Makefile-style commands for common development tasks
Run with: python scripts/dev.py <command>
"""

import subprocess
import sys
import os


def run(command: str):
    """Run a shell command"""
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        sys.exit(result.returncode)


def install():
    """Install dependencies"""
    print("📦 Installing dependencies...")
    run("pip install -r requirements.txt")
    run("playwright install chromium")
    print("✅ Installation complete!")


def dev():
    """Run development server"""
    print("🚀 Starting development server...")
    run("uvicorn main:app --reload --host 0.0.0.0 --port 8000")


def test():
    """Run tests"""
    print("🧪 Running tests...")
    run("python examples/test_api.py")


def docker_build():
    """Build Docker image"""
    print("🐳 Building Docker image...")
    run("docker-compose build")


def docker_up():
    """Start Docker services"""
    print("🐳 Starting Docker services...")
    run("docker-compose up -d")
    print("✅ Services started!")
    print("   API: http://localhost:8000")
    print("   Docs: http://localhost:8000/docs")


def docker_down():
    """Stop Docker services"""
    print("🐳 Stopping Docker services...")
    run("docker-compose down")


def docker_logs():
    """View Docker logs"""
    print("📋 Viewing logs...")
    run("docker-compose logs -f api")


def lint():
    """Run code linting"""
    print("🔍 Running linting...")
    if os.path.exists("venv/bin/black"):
        run("black . --check")
    else:
        print("⚠️  Black not installed. Run 'pip install black' to enable linting.")


def format_code():
    """Format code with black"""
    print("✨ Formatting code...")
    if os.path.exists("venv/bin/black"):
        run("black .")
    else:
        print("⚠️  Black not installed. Run 'pip install black' to enable formatting.")


def clean():
    """Clean cache and temporary files"""
    print("🧹 Cleaning...")
    run("find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true")
    run("find . -type f -name '*.pyc' -delete")
    run("find . -type d -name '*.egg-info' -exec rm -rf {} + 2>/dev/null || true")
    print("✅ Cleaned!")


def help_cmd():
    """Show available commands"""
    print("\n📚 Available commands:\n")
    commands = {
        "install": "Install dependencies",
        "dev": "Run development server",
        "test": "Run tests",
        "docker-build": "Build Docker image",
        "docker-up": "Start Docker services",
        "docker-down": "Stop Docker services",
        "docker-logs": "View Docker logs",
        "lint": "Run code linting",
        "format": "Format code with black",
        "clean": "Clean cache files",
        "help": "Show this help message"
    }
    
    for cmd, desc in commands.items():
        print(f"  {cmd:<15} {desc}")
    print()


def main():
    """Main entry point"""
    
    commands = {
        "install": install,
        "dev": dev,
        "test": test,
        "docker-build": docker_build,
        "docker-up": docker_up,
        "docker-down": docker_down,
        "docker-logs": docker_logs,
        "lint": lint,
        "format": format_code,
        "clean": clean,
        "help": help_cmd,
    }
    
    if len(sys.argv) < 2:
        help_cmd()
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command not in commands:
        print(f"❌ Unknown command: {command}")
        help_cmd()
        sys.exit(1)
    
    commands[command]()


if __name__ == "__main__":
    main()
