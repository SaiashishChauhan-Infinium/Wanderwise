from dotenv import load_dotenv

from app.services.ai.provider import get_ai_provider


load_dotenv()


def main():
    provider = get_ai_provider()

    print("Provider class:")
    print(type(provider).__name__)


if __name__ == "__main__":
    main()