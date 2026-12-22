
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import wave

from piper import PiperVoice

from dataclasses import dataclass


@dataclass
class SpeechSynthesisResult:
    audio_data: bytes
    content_type: str = "audio/wav"


class SpeechSynthesisService:
    VOICE_MODELS = {
        "en": "en_US-lessac-medium.onnx",
        "hi": "hi_IN-pratham-medium.onnx",
        "mr": "mr_IN-google-medium.onnx",
    }

    def synthesize(
        self,
        text: str,
        language: str | None = "en",
    ) -> SpeechSynthesisResult:
        text = text.strip()

        if not text:
            raise ValueError("Cannot synthesize empty text")

        language_code = (language or "en").lower().split("-")[0]
        model_name = self.VOICE_MODELS.get(
            language_code,
            self.VOICE_MODELS["en"],
        )

        voices_dir = Path(__file__).resolve().parents[3] / "voices"
        model_path = voices_dir / model_name

        if not model_path.is_file():
            raise FileNotFoundError(
                f"Piper voice model not found: {model_path}"
            )

        voice = self._load_voice(str(model_path))

        audio_buffer = BytesIO()

        with wave.open(audio_buffer, "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)

        return SpeechSynthesisResult(
            audio_data=audio_buffer.getvalue(),
        )

    @staticmethod
    @lru_cache(maxsize=3)
    def _load_voice(model_path: str) -> PiperVoice:
        return PiperVoice.load(model_path)
