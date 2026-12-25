from pathlib import Path


# Root directory of the project
BASE_DIR = Path(__file__).resolve().parents[2]

# Directory for locally generated data
DATA_DIR = BASE_DIR / "data"

# SQLite database file location
DATABASE_PATH = DATA_DIR / "querypilot.db"

# Local Ollama configuration

OLLAMA_BASE_URL = "http://127.0.0.1:11434"

OLLAMA_MODEL = "llama3.2:latest"

OLLAMA_TIMEOUT = 120.0

OLLAMA_TEMPERATURE = 0.1

OLLAMA_MAX_TOKENS = 512

OLLAMA_CONTEXT_WINDOW = 4096