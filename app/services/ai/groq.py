import json
import os

from groq import Groq

from app.schemas.planning import TripPlanningResult
from app.services.ai.base import AIProvider


class GroqProvider(AIProvider):
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not set")

        self.client = Groq(api_key=api_key)

    def generate_text(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty response")

        return content

    def generate_planning_result(
        self,
        prompt: str,
    ) -> TripPlanningResult:
        response = self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI travel planning assistant. "
                        "Understand the user's travel requirements, "
                        "communicate naturally in the appropriate language, "
                        "and return only the structured response requested "
                        "by the provided JSON schema."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "trip_planning_result",
                    "strict": True,
                    "schema": TripPlanningResult.model_json_schema(),
                },
            },
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("Groq returned an empty planning response")

        data = json.loads(content)

        return TripPlanningResult.model_validate(data)