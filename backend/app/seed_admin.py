from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password


def main():
    if not settings.admin_password or len(settings.admin_password) < 12 or settings.admin_password.startswith("replace"):
        raise SystemExit("Configure a private admin password of at least 12 characters")
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        email = settings.admin_email.lower()
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"Admin already exists: {email}")
            return
        admin = User(
            name="System Administrator",
            email=email,
            hashed_password=hash_password(settings.admin_password),
            role="admin",
        )
        db.add(admin)
        db.commit()
        print(f"Created admin account: {email}")
        print("Change the configured admin password and keep it private.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
