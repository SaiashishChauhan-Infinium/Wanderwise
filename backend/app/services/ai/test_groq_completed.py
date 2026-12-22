from dotenv import load_dotenv

from app.services.ai.groq import GroqProvider


load_dotenv()


def main():
    provider = GroqProvider()

    result = provider.generate_planning_result(
        """
        You are helping a user plan a trip.

        The user has provided all important information:

        Origin: Pune, India
        Destination: Goa, India
        Duration: 3 days
        Travel dates: 2026-12-10 to 2026-12-12
        Budget: 30000 INR
        Travelers: 2
        Preferences:
        - beaches
        - local food
        - relaxed sightseeing
        - nightlife

        The user wants a practical 3-day Goa itinerary.

        All important information is available.

        Therefore:

        1. The status MUST be "completed".
        2. The questions list MUST be empty.
        3. Create a 3-day itinerary.
        4. Each day should contain several useful activities.
        5. Include realistic times.
        6. Include locations.
        7. Keep the plan within the stated budget as much as reasonably possible.
        8. Return only the structured response.
        """
    )

    print("\nCompleted planning result:\n")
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