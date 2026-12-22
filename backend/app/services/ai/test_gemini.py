from dotenv import load_dotenv

from app.services.ai.gemini import GeminiProvider


load_dotenv()


def main():
    provider = GeminiProvider()

    response = provider.generate_text(
        "In one sentence, explain why Goa is a popular travel destination."
    )

    print("\nGemini response:\n")
    print(response)


if __name__ == "__main__":
    main()