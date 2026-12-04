import re
import shutil
import subprocess

from pathlib import Path


class FFmpegProcessor:

    def __init__(self):

        if shutil.which("ffmpeg") is None:
            raise RuntimeError("FFmpeg no está instalado.")

        if shutil.which("ffprobe") is None:
            raise RuntimeError("FFprobe no está instalado.")

    def get_duration(self, source: Path) -> float:

        command = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(source)
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True
        )

        return float(result.stdout.strip())

    def detect_silences(
        self,
        source: Path,
        threshold_db: int,
        min_duration: float
    ) -> list[tuple[float, float]]:

        command = [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i", str(source),
            "-vn",
            "-af",
            f"silencedetect=noise={threshold_db}dB:d={min_duration}",
            "-f", "null",
            "-"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Error detectando silencios:\n{result.stderr}"
            )

        events = re.finditer(
            r"silence_(start|end):\s*([0-9]+(?:\.[0-9]+)?)",
            result.stderr
        )

        silences = []
        silence_start = None

        for event in events:

            event_type = event.group(1)
            timestamp = float(event.group(2))

            if event_type == "start":
                silence_start = timestamp

            elif event_type == "end" and silence_start is not None:

                silences.append((silence_start, timestamp))
                silence_start = None

        # Si el archivo termina mientras continúa el silencio.
        if silence_start is not None:

            duration = self.get_duration(source)

            if duration > silence_start:
                silences.append((silence_start, duration))

        return silences

    def extract_audio(
        self,
        source: Path,
        output: Path,
        start: float,
        duration: float,
        sample_rate: int = 16000,
        channels: int = 1
    ) -> None:

        output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        command = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
            "-y",

            "-ss", str(start),
            "-i", str(source),

            "-t", str(duration),

            "-vn",
            "-ac", str(channels),
            "-ar", str(sample_rate),
            "-c:a", "pcm_s16le",

            str(output)
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:

            raise RuntimeError(
                f"Error extrayendo fragmento de audio:\n{result.stderr}"
            )

        if not output.exists() or output.stat().st_size == 0:
            raise RuntimeError(
                f"FFmpeg no generó correctamente el archivo: {output}"
            )