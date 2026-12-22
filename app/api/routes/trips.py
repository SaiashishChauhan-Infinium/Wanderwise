import base64
from uuid import UUID

from fastapi import Form
from fastapi import File, UploadFile
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.itinerary import ItineraryItem
from app.models.message import TripMessage
from app.models.trip import Trip
from app.schemas.itinerary import ItineraryItemResponse
from app.schemas.message import MessageCreate, MessageResponse
from app.schemas.trip import TripCreate, TripResponse, TripUpdate

from app.services.planning_service import PlanningService
from app.services.speech.transcription import SpeechTranscriptionService
from app.services.speech.synthesis import SpeechSynthesisService

from app.api.deps import get_current_user
from app.models.user import User


router = APIRouter(
    prefix="/trips",
    tags=["Trips"],
)

@router.post("/", response_model=TripResponse)
def create_trip(
    trip_data: TripCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = Trip(
        user_id=current_user.id,
        **trip_data.model_dump(),
    )

    try:
        db.add(trip)
        db.commit()
        db.refresh(trip)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create trip.",
        )

    return trip



@router.get("/", response_model=list[TripResponse])
def get_my_trips(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trips = (
        db.query(Trip)
        .filter(Trip.user_id == current_user.id)
        .order_by(Trip.created_at.desc())
        .all()
    )

    return trips


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    return trip


@router.patch("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: UUID,
    trip_data: TripUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    update_data = trip_data.model_dump(exclude_unset=True)

    # Validate the final date range, including any date already saved.
    final_start = update_data.get("start_date", trip.start_date)
    final_end = update_data.get("end_date", trip.end_date)

    if (
        final_start is not None
        and final_end is not None
        and final_end < final_start
    ):
        raise HTTPException(
            status_code=422,
            detail="end_date cannot be before start_date",
        )

    for field, value in update_data.items():
        setattr(trip, field, value)

    try:
        db.commit()
        db.refresh(trip)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update trip.",
        )

    return trip


@router.delete("/{trip_id}", status_code=204)
def delete_trip(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    db.delete(trip)
    db.commit()

    return None


@router.post("/{trip_id}/message")
def create_message(
    trip_id: UUID,
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    planning_service = PlanningService()

    try:
        result = planning_service.process_message(
            trip_id=trip_id,
            user_message=message_data.content,
            response_language=message_data.response_language,
            db=db,
            current_user=current_user,
        )
    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )

    return result

@router.get(
    "/{trip_id}/messages",
    response_model=list[MessageResponse],
)
def get_messages(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    messages = (
        db.query(TripMessage)
        .filter(TripMessage.trip_id == trip_id)
        .order_by(TripMessage.created_at.asc())
        .all()
    )

    return messages

@router.post("/{trip_id}/voice")
async def create_voice_message(
    trip_id: UUID,
    file: UploadFile = File(...),
    language: str | None = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    audio_data = await file.read()

    if not audio_data:
        raise HTTPException(
            status_code=400,
            detail="Audio file is empty",
        )

    try:
        # 1. Convert user's voice to text
        transcription_service = SpeechTranscriptionService()

        transcription_result = transcription_service.transcribe(
            audio_data=audio_data,
            language=language,
            filename=file.filename or "audio.webm",
        )

        # 2. Send transcript to the AI travel planner
        planning_result = PlanningService().process_message(
            trip_id=trip_id,
            user_message=transcription_result.text,
            response_language=transcription_result.language,
            is_mixed_language=transcription_result.is_mixed_language,
            db=db,
            current_user=current_user,
        )

        # 3. Convert AI response to speech
        synthesis_service = SpeechSynthesisService()

        speech_result = synthesis_service.synthesize(
            text=planning_result.response_message,
            language=transcription_result.language,
        )

        # 4. Convert WAV bytes to Base64
        audio_base64 = base64.b64encode(
            speech_result.audio_data
        ).decode("utf-8")

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )

    return {
        "transcript": transcription_result.text,
        "detected_language": transcription_result.language,
        "is_mixed_language": transcription_result.is_mixed_language,
        "planning_result": planning_result,
        "audio": {
            "content_type": speech_result.content_type,
            "data": audio_base64,
        },
    }

@router.get(
    "/{trip_id}/itinerary",
    response_model=list[ItineraryItemResponse],
)
def get_itinerary(
    trip_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trip = db.get(Trip, trip_id)

    if trip is None or trip.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Trip not found",
        )

    itinerary_items = (
        db.query(ItineraryItem)
        .filter(ItineraryItem.trip_id == trip_id)
        .order_by(
            ItineraryItem.day_number.asc(),
            ItineraryItem.time.asc(),
        )
        .all()
    )

    return itinerary_items
