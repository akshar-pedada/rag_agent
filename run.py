import uvicorn
import os

if __name__ == "__main__":
    # Set the PYTHONPATH to include the project root
    os.environ["PYTHONPATH"] = os.getcwd()
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True, reload_excludes=["env", "venv"])


