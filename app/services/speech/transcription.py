from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import tempfile

from faster_whisper import WhisperModel


@dataclass
class TranscriptionResult:
    text: str
    language: str | None
    is_mixed_language: bool = False


@lru_cache(maxsize=1)
def get_local_whisper_model() -> WhisperModel:
    """Load the local Whisper model once and reuse it."""
    return WhisperModel(
        "medium",
        device="cpu",
        compute_type="int8",
    )


class SpeechTranscriptionService:
    """Transcribe uploaded audio locally using Faster-Whisper."""

    SUPPORTED_LANGUAGES = {"en", "hi", "mr"}

    def transcribe(
        self,
        audio_data: bytes,
        filename: str,
        language: str | None = None,
    ) -> TranscriptionResult:
        if not audio_data:
            raise ValueError("Audio data is empty.")

        model = get_local_whisper_model()

        # Use the original filename extension when possible.
        # Browser recordings are commonly WebM/Opus.
        suffix = Path(filename).suffix.lower() or ".webm"

        # Whisper works more reliably with a temporary file path
        # for this uploaded browser audio than with BytesIO.
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False,
        ) as temp_file:
            temp_file.write(audio_data)
            temp_audio_path = Path(temp_file.name)

        try:
            requested_language = (
                language.strip().lower()
                if language and language.strip().lower() in self.SUPPORTED_LANGUAGES
                else None
            )

            segments, info = model.transcribe(
                str(temp_audio_path),
                task="transcribe",
                language=requested_language,
                # language=None,
                beam_size=8,
                vad_filter=False,
                condition_on_previous_text=False,
                temperature=0.0,
            )

            # Consume the generator while the temporary file still exists.
            segments = list(segments)

            text = " ".join(
                segment.text.strip()
                for segment in segments
                if segment.text.strip()
            ).strip()

            if not text:
                raise RuntimeError(
                    "Whisper returned empty text. "
                    f"Audio size: {len(audio_data)} bytes; "
                    f"filename: {filename}; "
                    f"requested language: {requested_language}; "
                    f"detected language: {info.language}; "
                    f"duration: {info.duration:.2f} seconds."
                )

            detected_language = self._normalize_language(info.language)

            return TranscriptionResult(
                text=text,
                language=detected_language,
                is_mixed_language=self._detect_mixed_language(text),
            )

        finally:
            # Clean up the temporary audio file even if transcription fails.
            temp_audio_path.unlink(missing_ok=True)

    @staticmethod
    def _normalize_language(language: str | None) -> str | None:
        """Normalize Whisper's language result to the app's language codes."""
        if not language:
            return None

        normalized = language.strip().lower()

        language_map = {
            "english": "en",
            "en": "en",
            "hindi": "hi",
            "hi": "hi",
            "marathi": "mr",
            "mr": "mr",
        }

        return language_map.get(normalized, normalized)

    @staticmethod
    def _detect_mixed_language(text: str) -> bool:
        """Basic check for text containing both Devanagari and Latin characters."""
        has_devanagari = any(
            "\u0900" <= char <= "\u097F"
            for char in text
        )
        has_latin = any(
            ("a" <= char.lower() <= "z")
            for char in text
        )

        return has_devanagari and has_latin
