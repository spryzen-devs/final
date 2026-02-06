"""Entry point to run the Education Fair Aid Streamlit app."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", "app/main.py", "--server.headless", "true"],
        cwd=root,
    )
