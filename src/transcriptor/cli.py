"""This will be used to receive and validate command args"""

import argparse
import sys

from pathlib import Path

from transcriptor.config import TranscriptionConfig

from transcriptor.infrastructure.ffmpeg_processor import (
    FFmpegProcessor
)

from transcriptor.infrastructure.whisper_engine import (
    WhisperEngine
)

from transcriptor.services.audio_segmentation_service import (
    AudioSegmentationService
)

from transcriptor.services.subtitle_export_service import (
    SubtitleExportService
)

from transcriptor.services.transcription_service import (
    TranscriptionService
)


def parse_arguments():

    parser = argparse.ArgumentParser(
        prog="transcribir",
        description="Transcribe archivos multimedia utilizando Whisper."
    )

    parser.add_argument(
        "source",
        type=Path,
        help="Archivo multimedia MP3 o MP4."
    )

    parser.add_argument(
        "--model",
        default="small",
        help="Modelo Whisper. Predeterminado: small."
    )

    parser.add_argument(
        "--language",
        default="es",
        help="Idioma de transcripción. Predeterminado: es."
    )

    parser.add_argument(
        "--device",
        choices=["cuda", "cpu"],
        default="cpu",
        help="Dispositivo de procesamiento."
    )

    parser.add_argument(
        "--min-chunk",
        type=float,
        default=30.0,
        help="Duración mínima de los bloques."
    )

    parser.add_argument(
        "--target-chunk",
        type=float,
        default=60.0,
        help="Duración objetivo de los bloques."
    )

    parser.add_argument(
        "--silence-db",
        type=int,
        default=-35,
        help="Umbral de detección de silencio."
    )

    parser.add_argument(
        "--silence-duration",
        type=float,
        default=0.7,
        help="Duración mínima del silencio."
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescribe el archivo de salida sin preguntar."
    )

    return parser.parse_args()


def main():

    args = parse_arguments()

    source = args.source.resolve()

    if not source.exists() or not source.is_file():

        print(
            f"Error: el archivo no existe: {source}",
            file=sys.stderr
        )

        return 1

    if source.suffix.lower() not in (".mp3", ".mp4"):

        print(
            "Error: solamente se admiten archivos MP3 y MP4.",
            file=sys.stderr
        )

        return 1

    output = source.with_suffix(".sub")

    if output.exists() and not args.force:

        answer = input(
            f"El archivo {output.name} ya existe. "
            "¿Deseas sobrescribirlo? [s/N]: "
        )

        if answer.strip().lower() not in ("s", "si", "sí"):

            print("Operación cancelada.")
            return 0

    try:

        config = TranscriptionConfig(
            model_name=args.model,
            language=args.language,
            device=args.device,
            fp16=args.device == "cuda",

            min_chunk_duration=args.min_chunk,
            target_chunk_duration=args.target_chunk,

            silence_threshold_db=args.silence_db,
            silence_min_duration=args.silence_duration
        )

        print("Inicializando FFmpeg...")

        ffmpeg = FFmpegProcessor()

        segmentation = AudioSegmentationService(
            ffmpeg=ffmpeg,
            config=config
        )

        print(
            f"Cargando Whisper ({config.model_name}) "
            f"en {config.device.upper()}..."
        )

        whisper_engine = WhisperEngine(config)

        exporter = SubtitleExportService()

        def report_progress(chunk):

            print(
                f"Procesando bloque {chunk.index + 1}: "
                f"{chunk.start:.2f}s - {chunk.end:.2f}s"
            )

        transcription_service = TranscriptionService(
            segmentation=segmentation,
            whisper_engine=whisper_engine,
            exporter=exporter,
            config=config,
            on_chunk=report_progress
        )

        print(f"\nArchivo origen: {source}")
        print(f"Archivo destino: {output}\n")

        transcription_service.transcribe(
            source=source,
            output=output,
            overwrite=args.force or output.exists()
        )

        print("\nTranscripción finalizada correctamente.")
        print(f"Resultado: {output}")

        return 0

    except KeyboardInterrupt:

        print(
            "\nTranscripción interrumpida.",
            file=sys.stderr
        )

        return 130

    except Exception as error:

        print(
            f"\nError durante la transcripción: {error}",
            file=sys.stderr
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())