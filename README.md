# whisper.cpp Transcript Service

Service HTTP sederhana berbasis **whisper.cpp** supaya aplikasi lain bisa minta transkrip via API.

## Fitur
- `POST /transcribe` (upload file audio/video)
- `POST /transcribe-url` (ambil audio dari URL)
- Output JSON: `text`, `language`, `duration_ms`, `segments`
- Konversi otomatis ke WAV 16k mono via `ffmpeg`

## 1) Setup whisper.cpp
```bash
cd whisper_service
./scripts/setup_whisper_cpp.sh /opt base.en
```

## 2) Setup service
```bash
cd whisper_service
cp .env.example .env
# edit path kalau beda
```

Default `.env`:
- `WHISPER_CLI_PATH=/opt/whisper.cpp/build/bin/whisper-cli`
- `WHISPER_MODEL_PATH=/opt/whisper.cpp/models/ggml-base.en.bin`

## 3) Run
```bash
cd whisper_service
./scripts/run_service.sh
```

Service listen di `:8088`.

## Endpoint
### Health
```bash
curl http://localhost:8088/health
```

### Transcribe upload
```bash
curl -X POST http://localhost:8088/transcribe \
  -F "audio=@sample.mp3"
```

### Transcribe dari URL
```bash
curl -X POST http://localhost:8088/transcribe-url \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com/audio.mp3"}'
```

## Integrasi aplikasi lain
Aplikasi cukup kirim file/URL ke endpoint, tidak perlu tahu detail whisper.cpp.

## Catatan produksi
- Gunakan model yang sesuai resource (`base.en` cukup ringan)
- Untuk multi-request tinggi, jalankan di belakang queue/worker
- Bisa dipaketkan systemd atau Docker (lanjutan)
