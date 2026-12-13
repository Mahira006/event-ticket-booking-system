from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_serializer, field_validator


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Customer name is required")
        if len(value) < 2:
            raise ValueError("Customer name must contain at least 2 characters")
        return value


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class EventCreate(BaseModel):
    event_code: str = Field(min_length=2, max_length=50)
    name: str = Field(min_length=2, max_length=180)
    venue: str = Field(min_length=2, max_length=180)
    category: str = Field(min_length=2, max_length=50)
    event_datetime: datetime
    ticket_price: Decimal = Field(ge=0, decimal_places=2, max_digits=12)
    available_seats: int = Field(ge=1, strict=True, le=2147483647)

    @field_validator("name", "venue", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if len(value) < 2:
                raise ValueError("Name and venue must contain at least 2 characters")
        return value

    @field_validator("event_datetime")
    @classmethod
    def normalize_event_datetime(cls, value: datetime) -> datetime:
        return normalize_datetime(value)

    @field_validator("event_code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        value = value.strip().upper()
        if not value:
            raise ValueError("Event code is required")
        if len(value) < 2:
            raise ValueError("Event code must contain at least 2 characters")
        return value

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        normalized = value.strip().lower()
        if normalized not in {"concert", "conference", "sports", "theatre"}:
            raise ValueError("Unsupported event category")
        return normalized

    @field_validator("event_datetime")
    @classmethod
    def reject_past_event(cls, value: datetime) -> datetime:
        normalized = normalize_datetime(value)
        if normalized <= datetime.now(timezone.utc):
            raise ValueError("Event date must be in the future")
        return normalized


class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=2, max_length=50)
    name: str | None = Field(default=None, min_length=2, max_length=180)
    venue: str | None = Field(default=None, min_length=2, max_length=180)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    event_datetime: datetime | None = None
    ticket_price: Decimal | None = Field(default=None, ge=0, decimal_places=2, max_digits=12)
    available_seats: int | None = Field(default=None, ge=0, strict=True, le=2147483647)

    @field_validator("event_datetime")
    @classmethod
    def normalize_event_datetime(cls, value: datetime | None) -> datetime | None:
        return normalize_datetime(value) if value is not None else None

    @field_validator("event_code")
    @classmethod
    def normalize_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().upper()
        if not value:
            raise ValueError("Event code is required")
        if len(value) < 2:
            raise ValueError("Event code must contain at least 2 characters")
        return value

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        if normalized not in {"concert", "conference", "sports", "theatre"}:
            raise ValueError("Unsupported event category")
        return normalized

    @field_validator("event_datetime")
    @classmethod
    def normalize_update_datetime(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        normalized = normalize_datetime(value)
        if normalized <= datetime.now(timezone.utc):
            raise ValueError("Event date must be in the future")
        return normalized

    @field_validator("name", "venue")
    @classmethod
    def reject_blank_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) < 2:
            raise ValueError("This field is required and must contain at least 2 characters")
        return value


class EventOut(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    available_seats: int
    model_config = ConfigDict(from_attributes=True)

    @field_serializer("event_datetime")
    def serialize_event_datetime(self, value: datetime) -> datetime:
        return normalize_datetime(value)

    @field_serializer("ticket_price")
    def serialize_ticket_price(self, value: Decimal) -> float:
        return float(value)


class TicketInput(BaseModel):
    tickets: int = Field(ge=1, strict=True, le=2147483647)


class AddSeatsInput(BaseModel):
    seats: int = Field(ge=1, strict=True, le=2147483647)


class BookingOut(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
    event: EventOut
    model_config = ConfigDict(from_attributes=True)

    @field_serializer("booked_at")
    def serialize_booked_at(self, value: datetime) -> datetime:
        return normalize_datetime(value)

    @field_serializer("total_price")
    def serialize_total_price(self, value: Decimal) -> float:
        return float(value)


class AdminBookingOut(BookingOut):
    customer: UserOut = Field(validation_alias="user")
