import os
import subprocess
import sys


port = os.getenv("PORT", "8501").strip() or "8501"

command = [
    sys.executable,
    "-m",
    "streamlit",
    "run",
    "app.py",
    "--server.address",
    "0.0.0.0",
    "--server.port",
    port,
    "--server.headless",
    "true",
]

raise SystemExit(subprocess.call(command))
