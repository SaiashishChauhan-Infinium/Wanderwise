import os
import time

from google import genai

from app.schemas.planning import TripPlanningResult
from app.services.ai.base import AIProvider


class GeminiProvider(AIProvider):
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")

        self.client = genai.Client(api_key=api_key)

    def generate_text(self, prompt: str) -> str:
        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                interaction = self.client.interactions.create(
                    model="gemini-3.8-live",
                    input=prompt,
                )

                if not interaction.output_text:
                    raise RuntimeError("Gemini returned an empty response")

                return interaction.output_text

            except Exception:
                if attempt == max_attempts - 1:
                    raise

                print(
                    f"Gemini request failed. "
                    f"Retrying in 3 seconds... ({attempt + 1}/{max_attempts})"
                )

                time.sleep(3)

    def generate_planning_result(
        self,
        prompt: str,
    ) -> TripPlanningResult:
        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                interaction = self.client.interactions.create(
                    model="gemini-3.8-flash",
                    input=prompt,
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": TripPlanningResult.model_json_schema(),
                    },
                )

                if not interaction.output_text:
                    raise RuntimeError("Gemini returned an empty response")

                return TripPlanningResult.model_validate_json(
                    interaction.output_text
                )

            except Exception as exc:
                error_text = str(exc)

                if "503" not in error_text and "service_unavailable" not in error_text:
                    raise

                if attempt == max_attempts - 1:
                    raise

                print(
                    "Gemini service is temporarily unavailable. "
                    f"Retrying in 3 seconds... ({attempt + 1}/{max_attempts})"
                )

                time.sleep(3)