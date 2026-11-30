import traceback
import uuid
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from .. import db
from ..auth import current_user
from ..config import UPLOAD_DIR
from ..services import rag

router = APIRouter(prefix="/documents", tags=["documents"])


def _process(doc_id, path):
    try:
        pages, chunks = rag.ingest(Path(path), doc_id)
        sql, args = "UPDATE docs SET status='ready',pages=?,chunks=? WHERE id=?", (pages, chunks, doc_id)
    except Exception:
        traceback.print_exc()  # shows e.g. 'tesseract is not installed' in the server log
        sql, args = "UPDATE docs SET status='failed' WHERE id=?", (doc_id,)
    with db.conn() as c:
        c.execute(sql, args)


def get_doc(doc_id, uid):
    with db.conn() as c:
        d = c.execute("SELECT * FROM docs WHERE id=? AND user_id=?", (doc_id, uid)).fetchone()
    if not d:
        raise HTTPException(404, "Document not found.")
    return d


@router.post("/upload")
async def upload(bg: BackgroundTasks, file: UploadFile = File(...), uid: int = Depends(current_user)):
    ext = Path(file.filename).suffix.lower()
    if ext not in rag.SUPPORTED:
        raise HTTPException(400, f"Unsupported file type. Use {', '.join(rag.SUPPORTED)}.")
    doc_id = uuid.uuid4().hex
    path = UPLOAD_DIR / f"{doc_id}{ext}"
    path.write_bytes(await file.read())
    with db.conn() as c:
        c.execute("INSERT INTO docs(id,user_id,name,path,status) VALUES(?,?,?,?,'processing')",
                  (doc_id, uid, file.filename, str(path)))
    bg.add_task(_process, doc_id, str(path))
    return {"id": doc_id, "status": "processing"}


@router.get("")
def list_docs(uid: int = Depends(current_user)):
    with db.conn() as c:
        rows = c.execute("SELECT id,name,status,pages,chunks,created FROM docs "
                         "WHERE user_id=? ORDER BY created DESC", (uid,)).fetchall()
    return [dict(r) for r in rows]


@router.get("/{doc_id}")
def one(doc_id: str, uid: int = Depends(current_user)):
    d = get_doc(doc_id, uid)
    return {k: d[k] for k in ("id", "name", "status", "pages", "chunks", "created")}


@router.delete("/{doc_id}")
def delete(doc_id: str, uid: int = Depends(current_user)):
    d = get_doc(doc_id, uid)
    rag.delete_vectors(doc_id)
    Path(d["path"]).unlink(missing_ok=True)
    with db.conn() as c:
        c.execute("DELETE FROM docs WHERE id=?", (doc_id,))
        c.execute("DELETE FROM messages WHERE doc_id=?", (doc_id,))
    return {"ok": True}
