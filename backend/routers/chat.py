import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from .. import db
from ..auth import current_user
from ..services import rag
from .documents import get_doc

router = APIRouter(tags=["chat"])


class ChatIn(BaseModel):
    doc_id: str
    question: str


def save(doc_id, uid, role, content, sources=None):
    with db.conn() as c:
        c.execute("INSERT INTO messages(doc_id,user_id,role,content,sources) VALUES(?,?,?,?,?)",
                  (doc_id, uid, role, content, json.dumps(sources or [])))


@router.post("/chat")
def chat(b: ChatIn, uid: int = Depends(current_user)):
    if get_doc(b.doc_id, uid)["status"] != "ready":
        raise HTTPException(400, "This document is still processing.")
    docs = rag.retrieve(b.doc_id, b.question)
    save(b.doc_id, uid, "user", b.question)
    sources = [{"page": (d.metadata.get("page", 0) or 0) + 1, "text": d.page_content[:280]} for d in docs]

    def events(): 
        answer = ""
        try:
            for token in rag.stream_answer(b.question, docs):
                answer += token
                yield json.dumps({"t": token}) + "\n"
            yield json.dumps({"sources": sources}) + "\n"
        except Exception as e:
            yield json.dumps({"error": f"Model error: {e}. Is Ollama running?"}) + "\n"
        finally:
            if answer:  
                save(b.doc_id, uid, "bot", answer, sources)

    return StreamingResponse(events(), media_type="application/x-ndjson")


@router.get("/documents/{doc_id}/messages")
def history(doc_id: str, uid: int = Depends(current_user)):
    get_doc(doc_id, uid)
    with db.conn() as c:
        rows = c.execute("SELECT role,content,sources,created FROM messages "
                         "WHERE doc_id=? AND user_id=? ORDER BY id", (doc_id, uid)).fetchall()
    return [{**dict(r), "sources": json.loads(r["sources"] or "[]")} for r in rows]


@router.delete("/documents/{doc_id}/messages")
def clear(doc_id: str, uid: int = Depends(current_user)):
    get_doc(doc_id, uid)
    with db.conn() as c:
        c.execute("DELETE FROM messages WHERE doc_id=? AND user_id=?", (doc_id, uid))
    return {"ok": True}
