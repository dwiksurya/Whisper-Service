from pydantic import BaseModel
from pathlib import Path
import os


class Settings(BaseModel):
    whisper_cli_path: str = os.getenv("WHISPER_CLI_PATH", "/opt/whisper.cpp/build/bin/whisper-cli")
    whisper_model_path: str = os.getenv("WHISPER_MODEL_PATH", "/opt/whisper.cpp/models/ggml-base.en.bin")
    whisper_threads: int = int(os.getenv("WHISPER_THREADS", "4"))
    whisper_language: str = os.getenv("WHISPER_LANGUAGE", "auto")
    whisper_translate: bool = os.getenv("WHISPER_TRANSLATE", "false").lower() == "true"
    max_audio_mb: int = int(os.getenv("MAX_AUDIO_MB", "50"))
    api_key: str = os.getenv("API_KEY", "")
    port: int = int(os.getenv("PORT", "8888"))

    @property
    def max_audio_bytes(self) -> int:
        return self.max_audio_mb * 1024 * 1024

    def validate_paths(self) -> None:
        if not Path(self.whisper_cli_path).exists():
            raise FileNotFoundError(f"whisper-cli not found: {self.whisper_cli_path}")
        if not Path(self.whisper_model_path).exists():
            raise FileNotFoundError(f"model not found: {self.whisper_model_path}")
        if not self.api_key:
            raise ValueError("API_KEY is required")


settings = Settings()
