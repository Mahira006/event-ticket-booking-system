from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.dependencies import require_admin, require_customer
from app.models import Booking, Event, User
from app.schemas import AdminBookingOut, BookingOut

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.get("/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(require_customer)):
    return db.query(Booking).options(joinedload(Booking.event)).filter(
        Booking.user_id == user.id
    ).order_by(Booking.booked_at.desc()).all()


@router.get("/admin", response_model=list[AdminBookingOut])
def event_bookings(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(Booking).join(Booking.event).options(
        joinedload(Booking.event), joinedload(Booking.user)
    ).filter(Event.owner_id == admin.id).order_by(Booking.booked_at.desc()).all()


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db), user: User = Depends(require_customer)):
    booking = db.query(Booking).options(joinedload(Booking.event)).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
    event = db.get(Event, booking.event_id)
    if not event:
        db.rollback()
        raise HTTPException(status_code=404, detail="Event not found")
    event_time = event.event_datetime
    if event_time.tzinfo is None:
        event_time = event_time.replace(tzinfo=timezone.utc)
    if event_time <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Bookings cannot be cancelled after the event starts")
    updated = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == user.id,
        Booking.status == "confirmed",
    ).update({Booking.status: "cancelled"}, synchronize_session=False)
    if updated != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="This booking has already been cancelled")
    event_result = db.query(Event).filter(
        Event.id == booking.event_id,
        Event.available_seats <= 2147483647 - booking.tickets,
        Event.event_datetime > (datetime.now(timezone.utc).replace(tzinfo=None) if db.bind.dialect.name == "sqlite" else datetime.now(timezone.utc)),
    ).update(
        {Event.available_seats: Event.available_seats + booking.tickets},
        synchronize_session=False,
    )
    if event_result != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Unable to restore ticket availability")
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(booking)
    return booking
