import os

from dotenv import load_dotenv

from app.services.speech.synthesis import (
    SpeechSynthesisService,
)


load_dotenv()


service = SpeechSynthesisService()

result = service.synthesize(
    "Hello! I am your AI travel assistant. "
    "I can help you plan your trip."
)

output_path = "test_tts.wav"

with open(
    output_path,
    "wb",
) as audio_file:

    audio_file.write(
        result.audio_data
    )

print(
    f"TTS audio created: {output_path}"
)