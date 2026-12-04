from pathlib import Path
from typing import Iterator

import torch
import whisper

from transcriptor.config import TranscriptionConfig
from transcriptor.models.subtitle_segment import SubtitleSegment


class WhisperEngine:

    def __init__(self, config: TranscriptionConfig):

        self.config = config

        if config.device == "cuda":

            if not torch.cuda.is_available():

                raise RuntimeError(
                    "CUDA no está disponible. "
                    "Comprueba PyTorch y la configuración de Docker."
                )

        self.model = whisper.load_model(
            config.model_name,
            device=config.device
        )

    def transcribe(
        self,
        audio_path: Path
    ) -> Iterator[SubtitleSegment]:

        result = self.model.transcribe(
            str(audio_path),

            language=self.config.language,

            task="transcribe",

            fp16=self.config.fp16,

            verbose=False,

            condition_on_previous_text=(
                self.config.condition_on_previous_text
            )
        )

        for segment in result["segments"]:

            text = segment["text"].strip()

            if not text:
                continue

            yield SubtitleSegment(
                start=float(segment["start"]),
                end=float(segment["end"]),
                text=text
            )