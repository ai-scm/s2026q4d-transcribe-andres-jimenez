from pathlib import Path
from typing import Iterator

from transcriptor.config import TranscriptionConfig
from transcriptor.infrastructure.ffmpeg_processor import FFmpegProcessor
from transcriptor.models.audio_chunk import AudioChunk


class AudioSegmentationService:

    def __init__(
        self,
        ffmpeg: FFmpegProcessor,
        config: TranscriptionConfig
    ):

        self.ffmpeg = ffmpeg
        self.config = config

    def _calculate_intervals(
        self,
        duration: float,
        silences: list[tuple[float, float]]
    ) -> list[tuple[float, float]]:

        intervals = []

        current_start = 0.0

        while current_start < duration:

            remaining = duration - current_start

            # El último fragmento puede ser inferior a 30 segundos.
            if remaining <= self.config.target_chunk_duration:

                intervals.append((current_start, duration))
                break

            min_cut = (
                current_start +
                self.config.min_chunk_duration
            )

            target_cut = min(
                current_start +
                self.config.target_chunk_duration,
                duration
            )

            candidates = []

            for silence_start, silence_end in silences:

                midpoint = (silence_start + silence_end) / 2

                if min_cut <= midpoint <= target_cut:
                    candidates.append(midpoint)

            if candidates:

                # Elegimos el silencio más cercano a los 60 segundos.
                cut = max(candidates)

            else:

                # No encontramos silencio: corte de seguridad.
                cut = target_cut

            intervals.append((current_start, cut))

            current_start = cut

        return intervals

    def iter_chunks(
        self,
        source: Path,
        temp_directory: Path
    ) -> Iterator[AudioChunk]:

        duration = self.ffmpeg.get_duration(source)

        silences = self.ffmpeg.detect_silences(
            source=source,
            threshold_db=self.config.silence_threshold_db,
            min_duration=self.config.silence_min_duration
        )

        intervals = self._calculate_intervals(
            duration=duration,
            silences=silences
        )

        for index, (start, end) in enumerate(intervals):

            output = temp_directory / f"audio_{index:05d}.wav"

            self.ffmpeg.extract_audio(
                source=source,
                output=output,
                start=start,
                duration=end - start,
                sample_rate=self.config.sample_rate,
                channels=self.config.channels
            )

            chunk = AudioChunk(
                index=index,
                start=start,
                end=end,
                path=output
            )

            try:

                yield chunk

            finally:

                # El archivo se elimina al terminar su procesamiento.
                output.unlink(missing_ok=True)