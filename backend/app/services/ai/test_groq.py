from dotenv import load_dotenv

from app.services.ai.groq import GroqProvider


load_dotenv()


def main():
    provider = GroqProvider()

    result = provider.generate_planning_result(
        """
        You are helping a user plan a trip.

        The user says:

        "I want to visit Goa, but I have not decided my travel dates yet."

        Determine whether you have enough information to create a complete
        itinerary.

        Important rules:

        1. The travel dates are missing.
        2. Therefore the status must be "needs_clarification".
        3. Ask the user for their travel dates.
        4. Do not create an itinerary yet.
        5. The destination is Goa.
        6. Return only the structured response.
        """
    )

    print("\nStructured planning result:\n")
    print(result)

    print("\nStatus:")
    print(result.status)

    print("\nQuestions:")
    for question in result.questions:
        print(f"- {question.id}: {question.question}")

    print("\nTrip details:")
    print(result.trip_details)

    print("\nItinerary:")
    print(result.itinerary)


if __name__ == "__main__":
    main()