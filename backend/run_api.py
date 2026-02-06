"""
Run FastAPI server.

Usage:
    python run_api.py
"""

import uvicorn

if __name__ == "__main__":
    print("🚀 Starting Disaster Aid API...")
    print("📍 API: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("\nPress CTRL+C to stop\n")
    
    uvicorn.run(
        "app.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
