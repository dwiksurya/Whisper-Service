from pathlib import Path
import tempfile

import httpx
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Header

from .config import settings
from .engine import transcribe_file
from .schemas import TranscribeResponse, TranscribeUrlRequest


app = FastAPI(title="whisper.cpp transcript service", version="1.0.0")


def require_api_key(x_api_key: str = Header(default="")):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="invalid api key")


@app.on_event("startup")
def startup_check():
    settings.validate_paths()


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(audio: UploadFile = File(...), _=Depends(require_api_key)):
    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty file")
    if len(data) > settings.max_audio_bytes:
        raise HTTPException(status_code=413, detail="file too large")

    with tempfile.NamedTemporaryFile(prefix="upload-", suffix=".bin", delete=True) as f:
        f.write(data)
        f.flush()
        result = transcribe_file(Path(f.name))
    return result


@app.post("/transcribe-url", response_model=TranscribeResponse)
async def transcribe_url(req: TranscribeUrlRequest, _=Depends(require_api_key)):
    with httpx.AsyncClient(timeout=60) as client:
        r = await client.get(req.url)
    if r.status_code != 200:
        raise HTTPException(status_code=400, detail=f"failed to download url: {r.status_code}")
    if len(r.content) > settings.max_audio_bytes:
        raise HTTPException(status_code=413, detail="file too large")

    with tempfile.NamedTemporaryFile(prefix="url-audio-", suffix=".bin", delete=True) as f:
        f.write(r.content)
        f.flush()
        result = transcribe_file(Path(f.name))
    return result
