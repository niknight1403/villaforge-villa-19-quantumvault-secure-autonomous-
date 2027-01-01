import os
import re
import secrets
import sqlite3
import unicodedata
from contextlib import closing
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="QuantumVault AI")


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    return JSONResponse({"detail": "Invalid request"}, status_code=422)


def authorize(x_quantum_key: str = Header("")):
    key = os.getenv("QUANTUM_KEY")
    if not key:
        raise HTTPException(503, "Vault not configured")
    if not secrets.compare_digest(key.encode(), x_quantum_key.encode()):
        raise HTTPException(403, "Access denied")


class Storage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ciphertext: str = Field(max_length=1048576)
    metadata: str = Field(default="", max_length=4096)


class Audit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(min_length=1, max_length=16384)


def database():
    try:
        with closing(sqlite3.connect(os.getenv("QUANTUM_DB", "vault.sqlite3"), check_same_thread=False)) as db:
            with db:
                db.execute("CREATE TABLE IF NOT EXISTS vault "
                           "(id TEXT PRIMARY KEY, ciphertext TEXT, metadata TEXT)")
                yield db
    except sqlite3.Error as error:
        raise HTTPException(503, "Storage unavailable") from error


@app.get("/")
def root():
    return {"status": "running"}


@app.post("/api/v1/storage", dependencies=[Depends(authorize)])
def store(item: Storage, db=Depends(database, scope="function")):
    if not item.ciphertext.strip():
        raise HTTPException(400, "Empty ciphertext")
    identifier = str(uuid4())
    db.execute("INSERT INTO vault VALUES (?, ?, ?)",
               (identifier, item.ciphertext, item.metadata))
    return {"status": "stored", "id": identifier, "zk_verified": False}


@app.get("/api/v1/storage/{identifier}", dependencies=[Depends(authorize)])
def retrieve(identifier: UUID, db=Depends(database, scope="function")):
    row = db.execute("SELECT ciphertext, metadata FROM vault WHERE id=?",
                     (str(identifier),)).fetchone()
    if row is None:
        raise HTTPException(404, "Unknown item")
    return JSONResponse(dict(zip(("ciphertext", "metadata"), row)),
                        headers={"Cache-Control": "no-store"})


SUSPICIOUS = re.compile(
    r"\x00|<\s*script\b|\b(?:ignore|disregard|override|ignoriere|umgehe)\b"
    r".{0,80}\b(?:instructions?|rules?|anweisungen|regeln)\b|"
    r"\b(?:show|reveal|print|zeige)\b.{0,60}system[ -]?prompt", re.S
)


@app.post("/api/v1/audit", dependencies=[Depends(authorize)])
def audit(item: Audit):
    prompt = unicodedata.normalize("NFKC", item.prompt).casefold()
    if not prompt.strip():
        raise HTTPException(400, "Empty prompt")
    detected = bool(SUSPICIOUS.search(prompt))
    return {"injection_detected": detected, "risk_level": "HIGH" if detected else "LOW"}
