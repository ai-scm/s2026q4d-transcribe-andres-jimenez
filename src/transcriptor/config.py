"""Manages the transcriptions configurations"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class TranscriptionConfig:

    # Whisper
    model_name: str = "small"
    language: str = "es"
    device: str = "cuda"
    fp16: bool = True

    # Audio
    sample_rate: int = 16000
    channels: int = 1

    # Segmentación
    min_chunk_duration: float = 30.0
    target_chunk_duration: float = 60.0

    # Detección de silencios
    silence_threshold_db: int = -35
    silence_min_duration: float = 0.7

    # Whisper
    condition_on_previous_text: bool = False

    # Temporales
    temp_directory: Path = Path("/tmp/transcriptor")

    def __post_init__(self):

        if self.min_chunk_duration <= 0:
            raise ValueError("La duración mínima debe ser positiva.")

        if self.target_chunk_duration < self.min_chunk_duration:
            raise ValueError(
                "La duración objetivo debe ser mayor o igual "
                "a la duración mínima."
            )

        if self.sample_rate <= 0:
            raise ValueError("La frecuencia de muestreo debe ser positiva.")

        if self.channels != 1:
            raise ValueError("Actualmente solo se admite audio mono.")

        if self.device not in ("cuda", "cpu"):
            raise ValueError("Dispositivo no soportado.")