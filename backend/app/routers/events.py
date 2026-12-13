from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.dependencies import require_admin, require_customer
from app.models import Booking, Event, User
from app.schemas import AddSeatsInput, EventCreate, EventOut, EventUpdate, TicketInput, BookingOut

router = APIRouter(prefix="/api/events", tags=["Events"])
EVENT_CATEGORIES = ["concert", "conference", "sports", "theatre"]


def db_time(db, value):
    normalized = as_utc(value)
    return normalized.replace(tzinfo=None) if db.bind.dialect.name == "sqlite" else normalized


def utc_now():
    return datetime.now(timezone.utc)


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    now = utc_now()
    return db.query(Event).filter(Event.event_datetime > db_time(db, now)).order_by(Event.event_datetime).all()


@router.get("/categories", response_model=list[str])
def list_categories():
    return EVENT_CATEGORIES


@router.get("/mine", response_model=list[EventOut])
def list_my_events(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(Event).filter(Event.owner_id == admin.id).order_by(Event.event_datetime).all()


@router.get("/search", response_model=list[EventOut])
def search_events(
    q: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    now = db_time(db, utc_now())
    query = db.query(Event).filter(Event.event_datetime > now)
    if q:
        query = query.filter(or_(Event.name.ilike(f"%{q}%"), Event.venue.ilike(f"%{q}%")))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))
    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))
    if date_from:
        query = query.filter(Event.event_datetime >= db_time(db, date_from))
    if date_to:
        query = query.filter(Event.event_datetime <= db_time(db, date_to))
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)
    return query.order_by(Event.event_datetime).all()


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    event = Event(**payload.model_dump(), owner_id=admin.id)
    db.add(event)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if "event_code" in str(exc.orig).lower() or "uq" in str(exc.orig).lower():
            raise HTTPException(status_code=409, detail="Event code already exists")
        raise HTTPException(status_code=400, detail="Event contains invalid values")
    db.refresh(event)
    return event


@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event or event.owner_id != admin.id:
        raise HTTPException(status_code=404, detail="Event not found")
    updates = payload.model_dump(exclude_unset=True)
    updates.pop("available_seats", None)
    if not updates:
        raise HTTPException(status_code=400, detail="At least one editable event field is required")
    for key, value in updates.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{key} cannot be null")
        setattr(event, key, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if "event_code" in str(exc.orig).lower() or "uq" in str(exc.orig).lower():
            raise HTTPException(status_code=409, detail="Event code already exists")
        raise HTTPException(status_code=400, detail="Event update contains invalid values")
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event or event.owner_id != admin.id:
        raise HTTPException(status_code=404, detail="Event not found")
    if db.query(Booking).filter(Booking.event_id == event_id).first():
        raise HTTPException(status_code=409, detail="Cannot delete an event with booking history")
    db.delete(event)
    db.commit()


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, payload: AddSeatsInput, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    event = db.get(Event, event_id)
    if not event or event.owner_id != admin.id:
        raise HTTPException(status_code=404, detail="Event not found")
    updated = db.query(Event).filter(Event.id == event_id, Event.owner_id == admin.id,
        Event.available_seats <= 2147483647 - payload.seats).update(
        {Event.available_seats: Event.available_seats + payload.seats}, synchronize_session=False)
    if updated != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Seat capacity limit exceeded")
    db.commit()
    db.refresh(event)
    return event


@router.post("/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book_event(
    event_id: int,
    payload: TicketInput,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key", min_length=1, max_length=64),
    db: Session = Depends(get_db),
    user: User = Depends(require_customer),
):
    if idempotency_key:
        existing = db.query(Booking).options(joinedload(Booking.event)).filter(
            Booking.idempotency_key == idempotency_key
        ).first()
        if existing:
            if existing.user_id == user.id and existing.event_id == event_id and existing.tickets == payload.tickets:
                return existing
            raise HTTPException(status_code=409, detail="This booking request key has already been used")

    # Conditional UPDATE is atomic: only one concurrent request can consume the remaining seats.
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if as_utc(event.event_datetime) <= utc_now():
        raise HTTPException(status_code=400, detail="This event has already started")
    result = db.query(Event).filter(
        Event.id == event_id,
        Event.available_seats >= payload.tickets,
        Event.event_datetime > db_time(db, utc_now()),
    ).update({Event.available_seats: Event.available_seats - payload.tickets}, synchronize_session=False)
    if result != 1:
        db.rollback()
        if idempotency_key:
            existing = db.query(Booking).options(joinedload(Booking.event)).filter(
                Booking.idempotency_key == idempotency_key
            ).first()
            if existing and existing.user_id == user.id and existing.event_id == event_id and existing.tickets == payload.tickets:
                return existing
            if existing:
                raise HTTPException(status_code=409, detail="This booking request key has already been used")
        raise HTTPException(status_code=409, detail="Not enough seats available")
    db.refresh(event)
    total = event.ticket_price * payload.tickets
    if total > Decimal("9999999999.99"):
        db.rollback()
        raise HTTPException(status_code=422, detail="Booking total exceeds supported monetary limit")
    booking = Booking(
        user_id=user.id,
        event_id=event_id,
        tickets=payload.tickets,
        total_price=total.quantize(Decimal("0.01")),
        status="confirmed",
        idempotency_key=idempotency_key,
    )
    db.add(booking)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if idempotency_key:
            existing = db.query(Booking).options(joinedload(Booking.event)).filter(
                Booking.idempotency_key == idempotency_key
            ).first()
            if existing and existing.user_id == user.id and existing.event_id == event_id and existing.tickets == payload.tickets:
                return existing
            raise HTTPException(status_code=409, detail="This booking request key has already been used")
        raise
    db.refresh(booking)
    return booking
