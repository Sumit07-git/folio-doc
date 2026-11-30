from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import db
from .config import FRONTEND_DIR
from .routers import auth, chat, documents

db.init()
app = FastAPI(title="Folio")
for r in (auth.router, documents.router, chat.router):
    app.include_router(r, prefix="/api")
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
