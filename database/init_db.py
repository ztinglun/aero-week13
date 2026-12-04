"""Initialize the course database configured in DATABASE_URL."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.db import init_database
if __name__ == "__main__":
    init_database()

