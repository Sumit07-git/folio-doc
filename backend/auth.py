import hashlib, hmac, os
from fastapi import Header, HTTPException
from .config import SECRET


def hash_pw(p, salt=None):
    salt = salt or os.urandom(16).hex()
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", p.encode(), salt.encode(), 100_000).hex()


def check_pw(p, stored):
    return hmac.compare_digest(hash_pw(p, stored.split("$")[0]), stored)


def _sig(uid):
    return hmac.new(SECRET.encode(), str(uid).encode(), hashlib.sha256).hexdigest()


def make_token(uid):
    return f"{uid}.{_sig(uid)}"


def current_user(authorization: str = Header(None)) -> int:
    try:
        uid, sig = authorization.replace("Bearer ", "").split(".")
        if hmac.compare_digest(sig, _sig(uid)):
            return int(uid)
    except Exception:
        pass
    raise HTTPException(401, "Please log in again.")
