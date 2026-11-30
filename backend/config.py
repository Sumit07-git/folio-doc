import os
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

UPLOAD_DIR = BASE / "data" / "uploads"
VECTOR_DIR = BASE / "vectordb"
DB_PATH = BASE / "data" / "app.db"
FRONTEND_DIR = BASE / "frontend"

LLM_MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 4
SECRET = os.environ["SECRET"]

for d in (UPLOAD_DIR, VECTOR_DIR):
    d.mkdir(parents=True, exist_ok=True)