"""Communicates with whisper and executes transcription"""

import tempfile

from pathlib import Path
from typing import Callable

from transcriptor.config import TranscriptionConfig

from transcriptor.services.audio_segmentation_service import (
    AudioSegmentationService
)

from transcriptor.services.subtitle_export_service import (
    SubtitleExportService
)

from transcriptor.infrastructure.whisper_engine import WhisperEngine

from transcriptor.models.subtitle_segment import SubtitleSegment


class TranscriptionService:

    def __init__(
        self,
        segmentation: AudioSegmentationService,
        whisper_engine: WhisperEngine,
        exporter: SubtitleExportService,
        config: TranscriptionConfig,
        on_chunk: Callable | None = None
    ):

        self.segmentation = segmentation
        self.whisper_engine = whisper_engine
        self.exporter = exporter
        self.config = config
        self.on_chunk = on_chunk

    def transcribe(
        self,
        source: Path,
        output: Path,
        overwrite: bool = False
    ) -> None:

        if output.exists() and not overwrite:

            raise FileExistsError(
                f"El archivo de salida ya existe: {output}"
            )

        # Inicializar el modelo antes de procesar los bloques.
        self.whisper_engine.load_model()

        output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.config.temp_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Archivo provisional para evitar publicar resultados incompletos.
        temporary_output = output.with_name(
            f".{output.name}.tmp"
        )

        try:

            with tempfile.TemporaryDirectory(
                prefix="transcriptor_",
                dir=self.config.temp_dir
            ) as temp_dir:

                temp_dir = Path(temp_dir)

                with self.exporter.open(temporary_output) as subtitle_file:

                    chunks = self.segmentation.iter_chunks(
                        source=source,
                        temp_dir=temp_dir
                    )

                    for chunk in chunks:

                        if self.on_chunk is not None:
                            self.on_chunk(chunk)

                        for segment in self.whisper_engine.transcribe(
                            chunk.path
                        ):

                            absolute_segment = SubtitleSegment(
                                start=chunk.start + segment.start,
                                end=chunk.start + segment.end,
                                text=segment.text
                            )

                            self.exporter.write_segment(
                                subtitle_file,
                                absolute_segment
                            )

                        # Liberamos las referencias del bloque.
                        del chunk

            # Publicamos el resultado únicamente cuando todo terminó.
            if output.exists() and not overwrite:
                raise FileExistsError(
                    f"El archivo de salida apareció durante "
                    f"el procesamiento: {output}"
                )

            temporary_output.replace(output)

        except Exception:

            temporary_output.unlink(missing_ok=True)

            raise