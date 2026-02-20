import sys
import os
from dotenv import load_dotenv

# Setup path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.append(os.path.join(project_root, "backend"))
load_dotenv(os.path.join(project_root, "backend", ".env"))

print("Attempting to import app.api.endpoints...")
try:
    from app.api.endpoints import search_movies
    print("Successfully imported search_movies.")
except Exception as e:
    print(f"Import Failed: {e}")
    import traceback
    traceback.print_exc()

if __name__ == "__main__":
    pass
