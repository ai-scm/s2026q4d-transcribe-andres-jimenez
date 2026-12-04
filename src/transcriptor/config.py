"""Manages the transcriptions configurations"""
import os

from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


def get_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.lower() in ("true", "1", "yes", "on")


@dataclass
class TranscriptionConfig:

    model_name: str = os.getenv("WHISPER_MODEL", "small")
    language: str = os.getenv("WHISPER_LANGUAGE", "es")

    device: str = os.getenv("WHISPER_DEVICE", "cpu")
    fp16: bool = get_bool("WHISPER_FP16", False)

    sample_rate: int = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    channels: int = int(os.getenv("AUDIO_CHANNELS", "1"))

    min_chunk: int = int(os.getenv("CHUNK_MIN_DURATION", "30"))
    target_chunk: int = int(os.getenv("CHUNK_TARGET_DURATION", "60"))

    silence_threshold: int = int(os.getenv("SILENCE_THRESHOLD", "-35"))
    silence_duration: float = float(os.getenv("SILENCE_DURATION", "0.7"))

    condition_on_previous_text: bool = get_bool(
        "CONDITION_ON_PREVIOUS_TEXT",
        False
    )

    temp_dir: str = os.getenv("TEMP_DIR", "/tmp/transcriptor")