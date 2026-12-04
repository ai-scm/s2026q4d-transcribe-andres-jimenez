from pathlib import Path
from typing import TextIO

from transcriptor.models.subtitle_segment import SubtitleSegment


class SubtitleExportService:

    @staticmethod
    def format_timestamp(seconds: float) -> str:

        total_milliseconds = round(seconds * 1000)

        hours, remainder = divmod(
            total_milliseconds,
            3_600_000
        )

        minutes, remainder = divmod(
            remainder,
            60_000
        )

        seconds, milliseconds = divmod(
            remainder,
            1000
        )

        return (
            f"{hours:02}:"
            f"{minutes:02}:"
            f"{seconds:02}."
            f"{milliseconds:03}"
        )

    def open(self, output: Path) -> TextIO:

        return output.open(
            mode="w",
            encoding="utf-8",
            newline="\n"
        )

    def write_segment(
        self,
        file: TextIO,
        segment: SubtitleSegment
    ) -> None:

        if segment.end <= segment.start:
            return

        text = segment.text.strip().replace("\n", " ")

        if not text:
            return

        start = self.format_timestamp(segment.start)
        end = self.format_timestamp(segment.end)

        file.write(f"{start},{end}\n")
        file.write(f"{text}\n\n")
        file.flush()