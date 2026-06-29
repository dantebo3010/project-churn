# scanner.py
import os
import subprocess
from pathlib import Path

IGNORE = {'node_modules', '.git', 'dist', 'build', '__pycache__', '.env', 'venv', 'churn-env', '.next'}

def get_git_important_files(project_path: str) -> list[str]:
    try:
        result = subprocess.run(
            ['git', 'log', '--stat', '--pretty=format:', '-20'],
            cwd=project_path,
            capture_output=True,
            text=True
        )
        files = []
        for line in result.stdout.splitlines():
            line = line.strip()
            if line and '|' in line:
                filename = line.split('|')[0].strip()
                full_path = os.path.join(project_path, filename)
                if os.path.exists(full_path):
                    files.append(full_path)
        return list(dict.fromkeys(files))  # deduplicate
    except:
        return []

def scan(project_path: str, extra_ignore: set = None) -> list[str]:
    ignore = IGNORE | (extra_ignore or set())

    # pehle git se important files
    git_files = get_git_important_files(project_path)

    # phir walk karo andar tak
    all_files = []
    for root, dirs, filenames in os.walk(project_path):
        dirs[:] = [d for d in dirs if d not in ignore]
        for file in filenames:
            if file.endswith(('.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.go', '.cpp', '.env.example')):
                all_files.append(os.path.join(root, file))

    # git wali files pehle, baaki baad mein
    combined = git_files + [f for f in all_files if f not in git_files]
    return combined