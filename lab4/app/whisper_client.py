import asyncio
import httpx
import tempfile
import os
from pathlib import Path

async def transcribe(audio: bytes) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "input"
        wav = Path(tmp) / "audio.wav"

        src.write_bytes(audio)

        proc = await asyncio.create_subprocess_exec("ffmpeg", "-y", "-i", str(src), "-ar", "16000", "-ac", "1",
            "-c:a", "pcm_s16le", str(wav),
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )

        if await proc.wait() != 0:
            raise RuntimeError("Помилка конвертації аудіо")

        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                os.getenv("WHISPER_URL"),files={"file": ("audio.wav", wav.read_bytes(), "audio/wav")},
                data={
                    "language": "uk",
                    "temperature": "0.0",
                    "response_format": "json",
                },
            )

            response.raise_for_status()
            return response.json()["text"].strip()