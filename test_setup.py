"""
Quick test script to verify the full-stack setup.
"""

import requests
import time
import sys

def test_backend():
    """Test if backend API is running and responding."""
    print("🔍 Testing Backend API...")
    
    try:
        # Test health endpoint
        response = requests.get("http://localhost:8000/api/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend is running!")
            print(f"   Status: {data.get('status')}")
            print(f"   Version: {data.get('version')}")
            return True
        else:
            print(f"❌ Backend returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running or not accessible at localhost:8000")
        print("   Run: cd backend && python run_api.py")
        return False
    except Exception as e:
        print(f"❌ Error testing backend: {e}")
        return False


def test_frontend():
    """Test if frontend is running."""
    print("\n🔍 Testing Frontend...")
    
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        
        if response.status_code == 200:
            print("✅ Frontend is running!")
            print(f"   URL: http://localhost:5173")
            return True
        else:
            print(f"❌ Frontend returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Frontend is not running or not accessible at localhost:5173")
        print("   Run: cd frontend && npm run dev")
        return False
    except Exception as e:
        print(f"❌ Error testing frontend: {e}")
        return False


def main():
    print("=" * 60)
    print("🧪 FULL-STACK SETUP VERIFICATION")
    print("=" * 60)
    print()
    
    backend_ok = test_backend()
    frontend_ok = test_frontend()
    
    print("\n" + "=" * 60)
    print("📊 RESULTS")
    print("=" * 60)
    
    if backend_ok and frontend_ok:
        print("✅ Both backend and frontend are running correctly!")
        print("\n📍 Access Points:")
        print("   - Frontend: http://localhost:5173")
        print("   - API: http://localhost:8000")
        print("   - API Docs: http://localhost:8000/docs")
        print("\n✨ Full-stack setup is READY!")
        return 0
    else:
        print("⚠️  Some services are not running:")
        if not backend_ok:
            print("   ❌ Backend (FastAPI)")
        if not frontend_ok:
            print("   ❌ Frontend (React)")
        print("\n🔧 Start missing services and run this test again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
