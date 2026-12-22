from dotenv import load_dotenv

from app.services.speech.transcription import SpeechTranscriptionService


load_dotenv()


def main():
    service = SpeechTranscriptionService()

    audio_path = "test_audio.webm"

    with open(audio_path, "rb") as audio_file:
        audio_data = audio_file.read()

    text = service.transcribe(
        audio_data=audio_data,
        filename="test_audio.webm",
    )

    print()
    print("Transcription:")
    print(text)


if __name__ == "__main__":
    main()