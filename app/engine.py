import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Tuple, Dict, Any

from .config import settings


def _ffmpeg_to_wav(src: Path, dst: Path) -> None:
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(dst)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _run_whisper(wav: Path, out_prefix: Path) -> Tuple[Dict[str, Any], float]:
    cmd = [
        settings.whisper_cli_path,
        "-m", settings.whisper_model_path,
        "-f", str(wav),
        "-oj",              # output json file
        "-of", str(out_prefix),
        "-t", str(settings.whisper_threads),
    ]

    if settings.whisper_language != "auto":
        cmd += ["-l", settings.whisper_language]
    if settings.whisper_translate:
        cmd += ["--translate"]

    start = time.perf_counter()
    p = subprocess.run(cmd, check=True, capture_output=True, text=True)
    duration_ms = (time.perf_counter() - start) * 1000

    json_file = Path(str(out_prefix) + ".json")
    if json_file.exists():
        data = json.loads(json_file.read_text(encoding="utf-8"))
    else:
        # fallback if JSON file missing
        data = {"text": p.stdout.strip()}

    return data, duration_ms


def transcribe_file(input_path: Path) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="whisper-service-") as td:
        td_path = Path(td)
        src = td_path / "input.bin"
        wav = td_path / "audio.wav"
        out_prefix = td_path / "result"

        shutil.copyfile(input_path, src)
        _ffmpeg_to_wav(src, wav)
        raw, duration_ms = _run_whisper(wav, out_prefix)

        text = raw.get("text", "").strip()
        segments = raw.get("transcription") or raw.get("segments") or []
        language = raw.get("language")

        return {
            "text": text,
            "language": language,
            "duration_ms": duration_ms,
            "segments": segments,
        }
