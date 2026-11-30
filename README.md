# Folio: private document Q&A (FastAPI + LangChain + Ollama)

1. Install Ollama, then: `ollama pull llama3.2` and `ollama pull nomic-embed-text`
2. `python -m venv venv && source venv/bin/activate` (Windows: `venv\Scripts\activate`)
3. `pip install -r requirements.txt`
4. `uvicorn backend.main:app --reload`
5. Open http://localhost:8000

Pages: `/` landing, `/login.html`, `/dashboard.html` (library + upload), `/chat.html?id=<doc>`.
Change models and chunking in `backend/config.py`; change SECRET before sharing.

## OCR (scanned PDFs and images)

Pages with no extractable text are OCR'd automatically. Install the Tesseract program once:

- Ubuntu/Debian: `sudo apt install tesseract-ocr`
- macOS: `brew install tesseract`
- Windows: install from https://github.com/UB-Mannheim/tesseract/wiki and add it to PATH

Other languages: install the language pack, then set `OCR_LANG` in `backend/services/loader.py` (e.g. `"eng+hin"`).

## Chat history and viewing your data

Chats are saved per user and per document in `data/app.db` (table `messages`) and reload when you reopen a document.
Browse all tables in a Firebase-style web UI:

    pip install sqlite-web
    sqlite_web data/app.db        # opens http://localhost:8080

Tables: `users`, `docs`, `messages`. Stop the server first if you want to edit rows.
