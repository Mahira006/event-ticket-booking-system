from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import settings


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def migrate_existing_schema():
    inspector = inspect(engine)
    with engine.begin() as connection:
        event_columns = {column["name"] for column in inspector.get_columns("events")}
        if "owner_id" not in event_columns:
            connection.execute(text(
                "ALTER TABLE events ADD COLUMN owner_id INTEGER REFERENCES users(id)"
            ))
            connection.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_events_owner_id ON events (owner_id)"
            ))

        booking_columns = {column["name"] for column in inspector.get_columns("bookings")}
        if "idempotency_key" not in booking_columns:
            connection.execute(text(
                "ALTER TABLE bookings ADD COLUMN idempotency_key VARCHAR(64)"
            ))
        connection.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS uq_bookings_idempotency_key "
            "ON bookings (idempotency_key)"
        ))

        if settings.database_url.startswith("postgresql"):
            preflight = [
                "DO $$ BEGIN "
                "IF EXISTS (SELECT 1 FROM events WHERE available_seats < 0 OR ticket_price < 0 "
                "OR category NOT IN ('concert','conference','sports','theatre')) THEN "
                "RAISE EXCEPTION 'Existing event rows violate business constraints'; END IF; "
                "IF EXISTS (SELECT 1 FROM bookings WHERE tickets <= 0 OR total_price < 0 "
                "OR status NOT IN ('confirmed','cancelled')) THEN "
                "RAISE EXCEPTION 'Existing booking rows violate business constraints'; END IF; "
                "IF EXISTS (SELECT 1 FROM users WHERE role NOT IN ('customer','admin')) THEN "
                "RAISE EXCEPTION 'Existing user rows violate business constraints'; END IF; "
                "END $$;",
                "ALTER TABLE events ALTER COLUMN ticket_price TYPE NUMERIC(12,2)",
                "ALTER TABLE bookings ALTER COLUMN total_price TYPE NUMERIC(12,2)",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_events_available_seats_nonnegative') THEN ALTER TABLE events ADD CONSTRAINT ck_events_available_seats_nonnegative CHECK (available_seats >= 0); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_events_ticket_price_nonnegative') THEN ALTER TABLE events ADD CONSTRAINT ck_events_ticket_price_nonnegative CHECK (ticket_price >= 0); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_events_category') THEN ALTER TABLE events ADD CONSTRAINT ck_events_category CHECK (category IN ('concert','conference','sports','theatre')); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_bookings_tickets_positive') THEN ALTER TABLE bookings ADD CONSTRAINT ck_bookings_tickets_positive CHECK (tickets > 0); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_bookings_total_price_nonnegative') THEN ALTER TABLE bookings ADD CONSTRAINT ck_bookings_total_price_nonnegative CHECK (total_price >= 0); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_bookings_status') THEN ALTER TABLE bookings ADD CONSTRAINT ck_bookings_status CHECK (status IN ('confirmed','cancelled')); END IF; END $$;",
                "DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='ck_users_role') THEN ALTER TABLE users ADD CONSTRAINT ck_users_role CHECK (role IN ('customer','admin')); END IF; END $$;",
            ]
            for statement in preflight:
                connection.execute(text(statement))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
