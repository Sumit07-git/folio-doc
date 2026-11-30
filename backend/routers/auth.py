import sqlite3
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .. import db
from ..auth import check_pw, hash_pw, make_token

router = APIRouter(prefix="/auth", tags=["auth"])


class Signup(BaseModel):
    name: str
    email: str
    password: str


class Login(BaseModel):
    email: str
    password: str


@router.post("/signup")
def signup(b: Signup):
    if len(b.password) < 6:
        raise HTTPException(400, "Password must be at least 6 characters.")
    try:
        with db.conn() as c:
            cur = c.execute("INSERT INTO users(name,email,pw) VALUES(?,?,?)",
                            (b.name.strip(), b.email.lower().strip(), hash_pw(b.password)))
        return {"token": make_token(cur.lastrowid), "name": b.name}
    except sqlite3.IntegrityError:
        raise HTTPException(400, "An account with this email already exists.")


@router.post("/login")
def login(b: Login):
    with db.conn() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (b.email.lower().strip(),)).fetchone()
    if not u or not check_pw(b.password, u["pw"]):
        raise HTTPException(401, "Incorrect email or password.")
    return {"token": make_token(u["id"]), "name": u["name"]}
