"""Manages the transcriptions configurations"""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class TranscriptionConfig:

    model_name: str
    language: str

    device: str
    compute_type: str
    cpu_threads: int

    sample_rate: int
    channels: int

    min_chunk_duration: int
    target_chunk_duration: int

    silence_threshold_db: float
    silence_min_duration: float

    condition_on_previous_text: bool

    temp_dir: Path

    @classmethod
    def from_env(cls):

        load_dotenv()

        return cls(
            model_name=os.environ["MODEL_NAME"],
            language=os.environ["LANGUAGE"],

            device=os.environ["DEVICE"],
            compute_type=os.environ["COMPUTE_TYPE"],
            cpu_threads=int(os.environ["CPU_THREADS"]),

            sample_rate=int(os.environ["SAMPLE_RATE"]),
            channels=int(os.environ["CHANNELS"]),

            min_chunk_duration=int(os.environ["MIN_CHUNK"]),
            target_chunk_duration=int(os.environ["TARGET_CHUNK"]),

            silence_threshold_db=float(
                os.environ["SILENCE_THRESHOLD_DB"]
            ),
            silence_min_duration=float(
                os.environ["SILENCE_DURATION"]
            ),

            condition_on_previous_text=(
                os.environ["CONDITION_ON_PREVIOUS_TEXT"].lower()
                in ("true", "1", "yes")
            ),

            temp_dir=Path(os.environ["TEMP_DIR"])
        )