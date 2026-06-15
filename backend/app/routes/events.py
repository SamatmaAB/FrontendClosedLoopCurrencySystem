from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid

from app.api.deps import get_db
from app.models.events import Event, EventParticipation, EventStatus, AttendanceStatus, RewardStatus
from app.models.users import User
from app.schemas.event import EventCreate, EventResponse, EventParticipationResponse
from sqlalchemy import and_

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_in: EventCreate,
    db: Session = Depends(get_db),
    current_user_id: uuid.UUID = None  # In production, extract from JWT token
):
    """
    Create a new event.
    Only admins or organizers should be able to create events.
    
    Args:
        event_in: EventCreate schema with title, description, venue, start_time, end_time, wallet_id
        db: Database session
        current_user_id: The ID of the user creating the event
    
    Returns:
        EventResponse with the created event details
    """
    if not current_user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Validate that start_time is before end_time
    if event_in.start_time >= event_in.end_time:
        raise HTTPException(
            status_code=400,
            detail="Event start_time must be before end_time"
        )
    
    # Create the new event
    new_event = Event(
        id=uuid.uuid4(),
        title=event_in.title,
        description=event_in.description,
        venue=event_in.venue,
        start_time=event_in.start_time,
        end_time=event_in.end_time,
        wallet_id=event_in.wallet_id,
        status=EventStatus.UPCOMING,
        created_by=current_user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    
    return new_event


@router.get("/", response_model=list[EventResponse])
def list_upcoming_events(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """
    List all upcoming events (filtered by status UPCOMING or ONGOING).
    Pagination is supported via skip and limit.
    
    Args:
        db: Database session
        skip: Number of records to skip (default 0)
        limit: Maximum number of records to return (default 20)
    
    Returns:
        List of EventResponse objects
    """
    # Query for upcoming or ongoing events, ordered by start_time
    events = db.query(Event).filter(
        Event.status.in_([EventStatus.UPCOMING, EventStatus.ONGOING])
    ).order_by(Event.start_time).offset(skip).limit(limit).all()
    
    return events


@router.post("/{event_id}/check-in", response_model=EventParticipationResponse, status_code=status.HTTP_200_OK)
def student_check_in(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user_id: uuid.UUID = None  # In production, extract from JWT token
):
    """
    Allow a student to check in to an event.
    Creates or updates the event participation record.
    
    Args:
        event_id: The ID of the event to check in to
        db: Database session
        current_user_id: The ID of the user checking in
    
    Returns:
        EventParticipationResponse with updated attendance_status = ATTENDED
    """
    if not current_user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Verify the event exists
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Verify the user exists
    user = db.query(User).filter(User.id == current_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if event is ongoing or has started
    now = datetime.now(timezone.utc)
    if now < event.start_time:
        raise HTTPException(
            status_code=400,
            detail="Event has not started yet"
        )
    
    # Check if event is already completed
    if event.status == EventStatus.COMPLETED or event.status == EventStatus.CANCELLED:
        raise HTTPException(
            status_code=400,
            detail="Event is no longer active"
        )
    
    # Find or create the participation record
    participation = db.query(EventParticipation).filter(
        and_(
            EventParticipation.event_id == event_id,
            EventParticipation.user_id == current_user_id
        )
    ).first()
    
    if not participation:
        # User is not registered, reject check-in
        raise HTTPException(
            status_code=400,
            detail="You are not registered for this event"
        )
    
    # Update attendance status to ATTENDED
    participation.attendance_status = AttendanceStatus.ATTENDED
    participation.checked_in_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(participation)
    
    return participation


@router.post("/{event_id}/register", response_model=EventParticipationResponse, status_code=status.HTTP_201_CREATED)
def register_for_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user_id: uuid.UUID = None  # In production, extract from JWT token
):
    """
    Register a student for an upcoming event.
    
    Args:
        event_id: The ID of the event to register for
        db: Database session
        current_user_id: The ID of the user registering
    
    Returns:
        EventParticipationResponse with attendance_status = REGISTERED
    """
    if not current_user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Verify the event exists
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Verify the user exists
    user = db.query(User).filter(User.id == current_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if event is still open for registration
    now = datetime.now(timezone.utc)
    if event.status == EventStatus.COMPLETED or event.status == EventStatus.CANCELLED:
        raise HTTPException(
            status_code=400,
            detail="Event is not available for registration"
        )
    
    # Check if already registered
    existing = db.query(EventParticipation).filter(
        and_(
            EventParticipation.event_id == event_id,
            EventParticipation.user_id == current_user_id
        )
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="You are already registered for this event"
        )
    
    # Create new participation record
    participation = EventParticipation(
        id=uuid.uuid4(),
        event_id=event_id,
        user_id=current_user_id,
        attendance_status=AttendanceStatus.REGISTERED,
        reward_status=RewardStatus.NOT_APPLICABLE
    )
    
    db.add(participation)
    db.commit()
    db.refresh(participation)
    
    return participation
