import os
import subprocess
import sys

def run_command(command, cwd=None):
    print(f"Running: {command}")
    subprocess.run(command, shell=True, check=True, cwd=cwd)

def setup():
    # 1. Change working directory to the script's own location
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # 2. Install uv if not installed
    try:
        subprocess.run(["uv", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Installing uv...")
        run_command("pip install uv")

    # 3. Create venv using uv
    if not os.path.exists(".venv"):
        print("Creating virtual environment...")
        run_command("uv venv")

    # 4. Install dependencies using uv pip
    # Dependencies: playwright, pypdf
    print("Installing dependencies...")
    run_command("uv pip install playwright pypdf flask")

    # 5. Install playwright browsers
    print("Installing playwright browsers...")
    python_exe = os.path.join(".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(".venv", "bin", "python")
    run_command(f'"{python_exe}" -m playwright install chromium')

    print("Setup complete.")

if __name__ == "__main__":
    setup()
