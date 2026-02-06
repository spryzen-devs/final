"""
Run Streamlit app for testing.

Usage:
    python run_streamlit.py
"""

import subprocess
import sys

if __name__ == "__main__":
    print("🎨 Starting Streamlit App...")
    print("📍 URL: http://localhost:8501")
    print("\nPress CTRL+C to stop\n")
    
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app/main.py"])
