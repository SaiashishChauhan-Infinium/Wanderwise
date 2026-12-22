from uuid import UUID

from sqlalchemy.orm import Session

from app.models.itinerary import ItineraryItem
from app.models.message import TripMessage
from app.models.trip import Trip
from app.services.ai.provider import get_ai_provider
from app.models.user import User

from app.services.itinerary_links import build_activity_actions

import re
from datetime import date
from decimal import Decimal, InvalidOperation

class PlanningService:
    def __init__(self):
        self.ai_provider = get_ai_provider()

    def process_message(
        self,
        trip_id: UUID,
        user_message: str,
        db: Session,
        response_language: str | None = None,
        is_mixed_language: bool = False,
        current_user: User | None = None,
    ):
        trip = db.get(Trip, trip_id)

        if trip is None:
            raise ValueError("Trip not found")

        # ---------------------------------------------------------
        # 1. Store the user's message
        # ---------------------------------------------------------

        user_message_record = TripMessage(
            trip_id=trip_id,
            role="user",
            content=user_message,
        )

        db.add(user_message_record)
        db.commit()

        # ---------------------------------------------------------
        # 2. Load the complete conversation
        # ---------------------------------------------------------

        messages = (
            db.query(TripMessage)
            .filter(TripMessage.trip_id == trip_id)
            .order_by(TripMessage.created_at.asc())
            .all()
        )

        conversation = []

        for message in messages:
            conversation.append(
                f"{message.role}: {message.content}"
            )

        # ---------------------------------------------------------
        # 3. Build the AI prompt
        # ---------------------------------------------------------

        prompt = self._build_prompt(
            trip=trip,
            conversation=conversation,
            response_language=response_language,
            is_mixed_language=is_mixed_language,
            current_user=current_user,
        )

        # ---------------------------------------------------------
        # 4. Ask the AI to plan
        # ---------------------------------------------------------

        planning_result = self.ai_provider.generate_planning_result(
            prompt
        )
        self._update_trip_details(
            trip=trip,
            planning_result=planning_result,
            db=db,
        )

        # ---------------------------------------------------------
        # 5. Save itinerary only when planning is completed
        # ---------------------------------------------------------

        if planning_result.status == "completed":
            self._save_itinerary(
                trip_id=trip_id,
                planning_result=planning_result,
                db=db,
            )

        # ---------------------------------------------------------
        # 6. Store assistant response
        # ---------------------------------------------------------

        assistant_message = planning_result.response_message

        assistant_message_record = TripMessage(
            trip_id=trip_id,
            role="assistant",
            content=assistant_message,
        )

        db.add(assistant_message_record)
        db.commit()

        return planning_result


    def _update_trip_details(self, trip, planning_result, db: Session):
        details = planning_result.trip_details

        if hasattr(details, "model_dump"):
            details = details.model_dump()
        elif not isinstance(details, dict):
            return

        def meaningful(value):
            if value is None:
                return False
            if isinstance(value, str):
                cleaned = value.strip()
                return bool(cleaned) and cleaned.lower() not in {
                    "not specified",
                    "unknown",
                    "none",
                    "null",
                    "n/a",
                }
            return True

        def parse_travel_dates(value):
            """Accept only an unambiguous ISO date or ISO date range."""
            if not isinstance(value, str):
                return None, None

            cleaned = value.strip()
            match = re.fullmatch(
                r"(\d{4}-\d{2}-\d{2})\s+(?:to|through|–|—|-)\s+"
                r"(\d{4}-\d{2}-\d{2})",
                cleaned,
                flags=re.IGNORECASE,
            )

            try:
                if match:
                    start = date.fromisoformat(match.group(1))
                    end = date.fromisoformat(match.group(2))
                    if end < start:
                        return None, None
                    return start, end

                single_date = date.fromisoformat(cleaned)
                return single_date, single_date
            except ValueError:
                return None, None

        def parse_budget(value):
            """
            Parse a budget only when the amount and currency are clear.
            Avoid interpreting arbitrary numbers in prose as a budget.
            """
            if not isinstance(value, str):
                return None, None

            cleaned = value.strip()
            currency_patterns = [
                (r"₹|INR\b|rupees?\b", "INR"),
                (r"\$\s*|USD\b|dollars?\b", "USD"),
                (r"€|EUR\b|euros?\b", "EUR"),
                (r"£|GBP\b|pounds?\b", "GBP"),
            ]

            detected_currencies = {
                currency
                for pattern, currency in currency_patterns
                if re.search(pattern, cleaned, flags=re.IGNORECASE)
            }

            # Do not guess when the currency is absent or ambiguous.
            if len(detected_currencies) != 1:
                return None, None

            amount_match = re.search(
                r"(?<![\w.])\d[\d,]*(?:\.\d{1,2})?(?![\w.])",
                cleaned,
            )
            if not amount_match:
                return None, None

            try:
                amount = Decimal(amount_match.group(0).replace(",", ""))
            except InvalidOperation:
                return None, None

            if amount <= 0:
                return None, None

            return amount, detected_currencies.pop()

        changed = False

        # Save core trip details only when the AI returns meaningful values.
        for field in ("origin", "destination", "description"):
            value = details.get(field)
            if meaningful(value):
                cleaned_value = value.strip() if isinstance(value, str) else value
                if getattr(trip, field) != cleaned_value:
                    setattr(trip, field, cleaned_value)
                    changed = True

        duration = details.get("duration_days")
        if meaningful(duration):
            try:
                duration = int(duration)
            except (TypeError, ValueError):
                duration = None

            if duration is not None and duration > 0:
                if trip.duration_days != duration:
                    trip.duration_days = duration
                    changed = True

        # Map clear travel dates into the existing database fields.
        start_date, end_date = parse_travel_dates(details.get("travel_dates"))
        if start_date is not None and end_date is not None:
            if trip.start_date != start_date:
                trip.start_date = start_date
                changed = True
            if trip.end_date != end_date:
                trip.end_date = end_date
                changed = True

            # Calculate duration only when the AI didn't provide a valid one.
            if not meaningful(duration):
                calculated_duration = (end_date - start_date).days + 1
                if trip.duration_days != calculated_duration:
                    trip.duration_days = calculated_duration
                    changed = True

        # Map the budget only when both amount and currency are explicit.
        budget_amount, budget_currency = parse_budget(details.get("budget"))
        if budget_amount is not None and budget_currency is not None:
            if trip.budget_amount != budget_amount:
                trip.budget_amount = budget_amount
                changed = True
            if trip.budget_currency != budget_currency:
                trip.budget_currency = budget_currency
                changed = True

        # Save only positive integer traveler counts.
        travelers = details.get("travelers")
        if meaningful(travelers):
            try:
                travelers = int(travelers)
            except (TypeError, ValueError):
                travelers = None

            if travelers is not None and travelers > 0:
                if trip.travelers_count != travelers:
                    trip.travelers_count = travelers
                    changed = True

        # Merge preferences without duplicates; retain existing preferences.
        preferences = details.get("preferences")
        if isinstance(preferences, list):
            existing = list(trip.preferences or [])
            existing_keys = {
                item.strip().casefold()
                for item in existing
                if isinstance(item, str)
            }
            merged = existing.copy()

            for item in preferences:
                if not isinstance(item, str) or not meaningful(item):
                    continue

                cleaned_item = item.strip()
                key = cleaned_item.casefold()

                if key not in existing_keys:
                    merged.append(cleaned_item)
                    existing_keys.add(key)

            if merged != existing:
                trip.preferences = merged
                changed = True

        # Generate a default title only when the current title is generic.
        destination = details.get("destination")
        if meaningful(destination) and (
            not trip.title
            or trip.title.strip().casefold() in {"new trip", "trip"}
        ):
            trip.title = f"{destination.strip()} Trip"
            changed = True
            
        allowed_transport = {
            "flight",
            "train",
            "bus",
            "car",
            "motorcycle",
            "mixed",
            "no_preference",
        }

        allowed_accommodation = {
            "budget_hotel",
            "comfortable_hotel",
            "luxury_hotel",
            "hostel",
            "resort",
            "homestay",
            "no_preference",
        }

        for field, allowed_values in (
            ("transport_preference", allowed_transport),
            ("accommodation_preference", allowed_accommodation),
        ):
            value = details.get(field)

            if not meaningful(value) or not isinstance(value, str):
                continue

            value = value.strip().lower().replace(" ", "_")

            if value in allowed_values and getattr(trip, field) != value:
                setattr(trip, field, value)
                changed = True

        if changed:
            db.add(trip)
            db.commit()
            db.refresh(trip)


    
    def _save_itinerary(self, trip_id: UUID, planning_result, db: Session):
        """
        Replace the itinerary only when a usable replacement exists.
        Preserve the current itinerary when the new result is missing or empty.
        """
        itinerary = planning_result.itinerary

        if itinerary is None:
            return

        new_items = [
            {
                "trip_id": trip_id,
                "day_number": day.day,
                "date": day.date,
                "time": activity.time,
                "title": activity.title,
                "description": activity.description,
                "location": activity.location,
                "actions": build_activity_actions(activity.location),
            }
            for day in itinerary.days
            for activity in day.activities
        ]

        if not new_items:
            return

        try:
            (
                db.query(ItineraryItem)
                .filter(ItineraryItem.trip_id == trip_id)
                .delete(synchronize_session=False)
            )

            db.add_all([ItineraryItem(**item) for item in new_items])
            db.commit()
        except Exception:
            db.rollback()
            raise


    def _build_prompt(
        self,
        trip: Trip,
        conversation: list[str],
        response_language: str | None = None,
        is_mixed_language: bool = False,
        current_user: User | None = None,
    ) -> str:
        conversation_text = "\n".join(conversation)

        profile_context = "No user profile defaults available."
        if current_user is not None:
            profile_context = f"""
        User profile defaults (use only when the trip does not specify a value):

        Home city: {current_user.home_city or "Not specified"}
        Travel style: {current_user.travel_style or "Not specified"}
        Preferred transport: {current_user.preferred_transport or "Not specified"}
        Preferred accommodation: {current_user.preferred_accommodation or "Not specified"}
        Default budget: {
            f"{current_user.default_budget_amount} {current_user.default_budget_currency}"
            if current_user.default_budget_amount is not None
            else "Not specified"
        }
        Travel interests: {
            ", ".join(current_user.travel_interests or []) or "Not specified"
        }
        """

        language_instruction = self._build_language_instruction(
            response_language=response_language,
            is_mixed_language=is_mixed_language,
        )

        return f"""
You are an AI travel planning assistant.

Your job is to understand the user's travel requirements,
ask useful clarification questions when important information
is missing, and eventually create a useful travel itinerary.

You are having a natural conversation with the user.

Trip information:

Origin:
{trip.origin}

Destination:
{trip.destination}

Duration:
{trip.duration_days}

Description:
{trip.description}

Conversation so far:

{conversation_text}

{language_instruction}

User profile defaults:

{profile_context}
Important planning rules:

1. If important information is missing, use:
   status = "needs_clarification"

2. If status is "needs_clarification":
   - provide at least one useful clarification question
   - make response_message conversational and natural
   - do not create an itinerary yet

3. If enough information is available, use:
   status = "completed"

4. When status is "completed":
   - provide a useful itinerary
   - provide a natural conversational response_message
   - response_message should briefly explain that the itinerary
     has been prepared

5. Do not ask for information that the user has already provided.

6. Remember information from earlier messages in the conversation.

7. If the user changes an earlier requirement, use the newest
   requirement.

8. Do not restart the conversation when the user changes one
   preference.

9. Keep the itinerary internally consistent with:
   - destination
   - dates
   - duration
   - travelers
   - budget
   - preferences

10. Do not invent unnecessary personal information about the user.

The trip_details object must include:
- transport_preference: a suitable transport option or null
- accommodation_preference: a suitable accommodation option or null

Use the user's profile defaults when appropriate, and use null
when there is no reliable value.

11. Return only the structured response requested by the schema.

The response_message is the actual message that will be shown
to the user, so it must be complete, natural, helpful, and
written in the appropriate language.

12. Use profile defaults only when the user has not specified a value for this trip.

13. Explicit trip requirements and the user's latest messages always override profile defaults.

14. Use the profile home city as the origin only when no trip origin or explicit origin is available.

15. Never treat a profile default as an explicit confirmation of trip dates or other essential missing information.

16. Do not expose private profile information unless it is relevant to the travel plan.

17. Return transport_preference and accommodation_preference
    as explicit structured fields in trip_details.
18. Prefer the user's explicit requirements for the current trip
    over profile defaults.
19. Use profile transport and accommodation defaults only when
    the user has not specified those preferences for this trip.
20. Never invent a preference or claim that the user explicitly
    requested something when it came only from a profile default.
21. Preserve the selected preference throughout later conversation
    unless the user changes it.
"""

    def _build_language_instruction(
        self,
        response_language: str | None,
        is_mixed_language: bool,
    ) -> str:
        if response_language == "mr":
            language_name = "Marathi"
        elif response_language == "hi":
            language_name = "Hindi"
        elif response_language == "en":
            language_name = "English"
        else:
            language_name = None

        if language_name:
            instruction = f"""
Language requirements:

The user's preferred response language is {language_name}.

Respond primarily in {language_name}.

Marathi and Hindi are separate languages.
Do not convert Marathi into Hindi merely because both languages
may use the Devanagari script.

Follow the user's latest language when the user changes language.

Natural English travel terms such as hotel, beach, nightlife,
budget, itinerary, taxi, flight, etc. may remain in English
when that sounds natural.

Do not unnecessarily translate proper nouns such as city names,
hotel names, attraction names, or place names.
"""

            if is_mixed_language:
                instruction += """
The user's speech is code-mixed.

A natural code-mixed response is allowed.
Do not force every English word into the Indian language.
Maintain the user's natural communication style while keeping
the response understandable.
"""

            return instruction

        return """
Language requirements:

Infer the appropriate response language from the user's latest
message.

Respond in the same language as the user's latest message whenever
possible.

If the user switches language, follow the latest language.

Marathi and Hindi are separate languages. Do not treat Devanagari
script alone as evidence that Marathi should be answered in Hindi.

Natural code-mixing with English is allowed when it matches the
user's communication style.

Do not unnecessarily translate proper nouns such as city names,
hotel names, attraction names, or place names.
"""