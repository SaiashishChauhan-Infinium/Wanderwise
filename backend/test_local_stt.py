
from faster_whisper import WhisperModel


def main():
    # "small" is a practical starting point for local multilingual testing.
    # The first run downloads the model.
    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8",
    )

    audio_path = input(
        "Enter the path to a short audio file (WAV, MP3, or supported format): "
    ).strip().strip('"')

    segments, info = model.transcribe(
        audio_path,
        task="transcribe",
        beam_size=5,
        vad_filter=True,
    )

    print(f"\nDetected language: {info.language}")
    print(f"Language probability: {info.language_probability:.2f}")
    print("\nTranscript:")

    transcript_parts = []

    for segment in segments:
        text = segment.text.strip()
        if text:
            print(text)
            transcript_parts.append(text)

    print("\nFull transcript:")
    print(" ".join(transcript_parts))


if __name__ == "__main__":
    main()
