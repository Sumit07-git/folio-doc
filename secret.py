import secrets
from pathlib import Path

env = Path(__file__).parent / ".env"

if env.exists() and "SECRET=" in env.read_text():
    print(".env already has a SECRET. Delete that line first if you want a new one.")
else:
    with env.open("a") as f:
        f.write(f"SECRET={secrets.token_hex(32)}\n")
    print("SECRET saved to .env")