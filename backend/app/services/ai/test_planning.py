from dotenv import load_dotenv

from app.services.ai.gemini import GeminiProvider


load_dotenv()


def main():
    provider = GeminiProvider()

    result = provider.generate_planning_result(
        """
        You are an AI travel planning assistant.

        The user says:
        "I want to visit Goa for a trip, but I have not decided the
        travel dates yet."

        Determine whether you have enough information to create an
        itinerary.

        IMPORTANT RULES:

        1. If important information is missing, the status MUST be
        "needs_clarification".

        2. When status is "needs_clarification", you MUST provide at least
        one clear question in the "questions" field.

        3. In this example, the travel dates are missing, so you MUST ask
        the user for their travel dates.

        4. Do not create an itinerary when important information is missing.

        5. Return only the structured response requested by the schema.
        """
    )

    print("\nStructured planning result:\n")
    print(result)

    print("\nStatus:")
    print(result.status)

    print("\nQuestions:")
    for question in result.questions:
        print(f"- {question.id}: {question.question}")


if __name__ == "__main__":
    main()