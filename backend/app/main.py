from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import Base, engine, migrate_existing_schema
from app import models  # noqa: F401 - registers ORM models
from app.routers import auth, events, bookings

Base.metadata.create_all(bind=engine)
migrate_existing_schema()

app = FastAPI(
    title="Event Ticket Booking API",
    description="REST API for event discovery, ticket booking and booking management.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
