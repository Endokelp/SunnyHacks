import subprocess
import os
import sys
import time
import shutil

# prefer 'py' launcher on windows to avoid msys2/cygwin python conflicts
PYTHON_CMD = "py" if os.name == "nt" else "python3"

def check_python_version():
    """ensure we are using a capable python version (3.12+)."""
    try:
        # try finding 3.12 specifically or fallback to default
        subprocess.run(["py", "-3.12", "--version"], capture_output=True, check=True)
        return ["py", "-3.12"]
    except (subprocess.CalledProcessError, FileNotFoundError):
        try:
             # fallback to just 'py' (likely 3.13 or latest)
            subprocess.run(["py", "--version"], capture_output=True, check=True)
            return ["py"]
        except:
             # fallback to system python
            return [sys.executable]

def setup_venv():
    """create and populate a virtual environment using the official python."""
    venv_path = os.path.abspath(os.path.join(os.getcwd(), ".venv"))
    python_cmd = check_python_version()
    
    # scripts/python.exe is the standard location on windows venvs
    venv_python = os.path.join(venv_path, "Scripts", "python.exe")

    if not os.path.exists(venv_path) or not os.path.exists(venv_python):
        print(f"📦 creating virtual environment using {' '.join(python_cmd)}...")
        subprocess.run(python_cmd + ["-m", "venv", ".venv"], check=True)
        print("✅ virtual environment created.")

    # check dependencies in the venv
    try:
        subprocess.run([venv_python, "-m", "uvicorn", "--version"], capture_output=True, check=True)
        subprocess.run([venv_python, "-m", "pip", "show", "pydantic"], capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("📥 installing dependencies (fastapi, uvicorn, pydantic)...")
        # install core deps
        subprocess.run([venv_python, "-m", "pip", "install", "fastapi", "uvicorn", "requests", "python-dotenv", "pydantic", "geopy"], check=True)
        print("✅ dependencies installed.")
    
    return venv_python

def run_dev():
    print("\n" + "="*50)
    print("🚀 medieval marginalia explorer — full stack mode")
    print("="*50 + "\n")
    
    try:
        python_exe = setup_venv()
    except Exception as e:
        print(f"❌ setup failed: {e}")
        print("   using fallback mode (limited functionality)...")
        python_exe = sys.executable

    # 1 start backend
    print("📡 Starting Backend (FastAPI)...")
    backend_process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "src.api.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000"],
        cwd=os.getcwd()
    )
    
    time.sleep(3)
    
    if backend_process.poll() is not None:
         print("❌ Backend failed to start.")
    else:
         print("✅ Backend is running.")

    # 2. Start Frontend
    print("🎨 Starting Frontend (Vite)...")
    frontend_process = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=os.path.join(os.getcwd(), "frontend"),
        shell=True 
    )
    
    print("\n" + "-"*50)
    print("✨ ALL SYSTEMS OPERATIONAL ✨")
    print(f"👉 Dashboard: http://localhost:5173")
    print(f"👉 API Docs:  http://localhost:8000/docs")
    print("-"*50)
    print("\nPress Ctrl+C to stop.\n")

    try:
        while True:
            if backend_process.poll() is not None:
                # print("❌ Backend died.")
                pass
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping...")
    finally:
        try:
            backend_process.terminate()
            frontend_process.terminate()
        except:
            pass
        print("👋 Done.")

if __name__ == "__main__":
    run_dev()
