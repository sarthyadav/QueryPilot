from pathlib import Path


# Root directory of the project
BASE_DIR = Path(__file__).resolve().parents[2]

# Directory for locally generated data
DATA_DIR = BASE_DIR / "data"

# SQLite database file location
DATABASE_PATH = DATA_DIR / "querypilot.db"