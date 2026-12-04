from faster_whisper import WhisperModel

from transcriptor.models.subtitle_segment import SubtitleSegment


class WhisperEngine:

    def __init__(self, config):

        self.config = config
        self.model = None

    def load_model(self):
        if self.model is not None:
            return

        print(
            f"Cargando Faster-Whisper "
            f"({self.config.model_name}) "
            f"en {self.config.device.upper()}..."
        )

        self.model = WhisperModel(
            self.config.model_name,
            device=self.config.device,
            compute_type=self.config.compute_type,
            cpu_threads=self.config.cpu_threads
        )

    def transcribe(self, audio_path):

        if self.model is None:
            raise RuntimeError(
                "El modelo de transcripción no ha sido inicializado."
            )

        segments, info = self.model.transcribe(
            str(audio_path),
            language=self.config.language,
            task="transcribe",
            beam_size=5,
            condition_on_previous_text=(
                self.config.condition_on_previous_text
            ),
            vad_filter=False,
            word_timestamps=False
        )

        for segment in segments:

            text = segment.text.strip()

            if not text:
                continue

            yield SubtitleSegment(
                start=segment.start,
                end=segment.end,
                text=text
            )