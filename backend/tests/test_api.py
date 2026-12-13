from datetime import datetime, timedelta, timezone


def future_date(days=30):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def event_payload(code="EVT-001", seats=10, price=100.0):
    return {
        "event_code": code,
        "name": "Python Community Conference",
        "venue": "Chennai Trade Centre",
        "category": "conference",
        "event_datetime": future_date(),
        "ticket_price": price,
        "available_seats": seats,
    }


def test_health_check(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_register_and_login(client):
    registered = client.post("/api/auth/register", json={
        "name": "A Customer", "email": "a@example.com", "password": "Password123!"
    })
    assert registered.status_code == 201
    assert registered.json()["role"] == "customer"
    login = client.post("/api/auth/login", json={
        "email": "a@example.com", "password": "Password123!"
    })
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["access_token"]


def test_duplicate_registration_rejected(client):
    payload = {"name": "A Customer", "email": "a@example.com", "password": "Password123!"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409


def test_public_registration_cannot_assign_admin(client):
    response = client.post("/api/auth/register", json={
        "name": "Bad Actor", "email": "bad@example.com",
        "password": "Password123!", "role": "admin"
    })
    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_admin_can_create_event_and_customer_cannot(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    created = client.post("/api/events", json=event_payload(), headers=admin)
    assert created.status_code == 201
    assert created.json()["event_code"] == "EVT-001"
    denied = client.post("/api/events", json=event_payload("EVT-002"), headers=customer)
    assert denied.status_code == 403


def test_admins_can_manage_only_their_own_events(client, admin_token, db_session):
    from app.models import User
    from app.security import create_access_token, hash_password

    other_admin = User(
        name="Other Admin",
        email="other-admin@example.com",
        hashed_password=hash_password("OtherPass123!"),
        role="admin",
    )
    db_session.add(other_admin)
    db_session.commit()
    db_session.refresh(other_admin)
    other_headers = {"Authorization": f"Bearer {create_access_token(str(other_admin.id))}"}
    owner_headers = {"Authorization": f"Bearer {admin_token}"}

    event = client.post("/api/events", json=event_payload(), headers=owner_headers).json()
    other_event = client.post("/api/events", json=event_payload("EVT-OTHER"), headers=other_headers).json()
    public_ids = [item["id"] for item in client.get("/api/events").json()]
    assert event["id"] in public_ids
    assert other_event["id"] in public_ids
    assert event["id"] in [item["id"] for item in client.get("/api/events/mine", headers=owner_headers).json()]
    assert [item["id"] for item in client.get("/api/events/mine", headers=other_headers).json()] == [other_event["id"]]
    assert client.put(f"/api/events/{event['id']}", json={"name": "Changed"}, headers=other_headers).status_code == 404
    assert client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 2}, headers=other_headers).status_code == 404
    assert client.delete(f"/api/events/{event['id']}", headers=other_headers).status_code == 404
    assert client.put(f"/api/events/{event['id']}", json={"name": "Updated by owner"}, headers=owner_headers).json()["name"] == "Updated by owner"
    assert client.delete(f"/api/events/{event['id']}", headers=owner_headers).status_code == 204


def test_admin_cannot_book_and_customer_cannot_view_admin_bookings(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(), headers=admin).json()

    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=admin).status_code == 403
    assert client.get("/api/bookings/admin", headers=customer).status_code == 403
    assert client.get("/api/bookings/me", headers=admin).status_code == 403


def test_admin_bookings_include_real_customer_details(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(price=500), headers=admin).json()
    client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=customer)

    response = client.get("/api/bookings/admin", headers=admin)
    assert response.status_code == 200
    assert response.json()[0]["customer"]["name"] == "Test Customer"
    assert response.json()[0]["customer"]["email"] == "customer@example.com"
    assert response.json()[0]["event"]["name"] == event["name"]
    assert response.json()[0]["tickets"] == 2
    assert response.json()[0]["total_price"] == 1000
    assert response.json()[0]["status"] == "confirmed"


def test_duplicate_event_code_rejected(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    assert client.post("/api/events", json=event_payload(), headers=headers).status_code == 201
    duplicate = client.post("/api/events", json=event_payload(), headers=headers)
    assert duplicate.status_code == 409


def test_booking_deducts_seats_and_stores_price(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(seats=5, price=125), headers=admin).json()
    booked = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=customer)
    assert booked.status_code == 201
    assert booked.json()["total_price"] == 250
    assert client.get("/api/events").json()[0]["available_seats"] == 3


def test_booking_idempotency_key_prevents_duplicate_booking(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}", "Idempotency-Key": "book-test-001"}
    event = client.post("/api/events", json=event_payload(seats=5, price=500), headers=admin).json()

    first = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=customer)
    replay = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=customer)

    assert first.status_code == 201
    assert replay.status_code == 201
    assert replay.json()["id"] == first.json()["id"]
    assert client.get("/api/events").json()[0]["available_seats"] == 3
    assert len(client.get("/api/bookings/me", headers=customer).json()) == 1


def test_event_categories_are_available(client):
    assert client.get("/api/events/categories").json() == ["concert", "conference", "sports", "theatre"]


def test_event_times_are_serialized_as_utc(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    payload = event_payload()
    payload["event_datetime"] = "2030-01-01T10:00:00"

    created = client.post("/api/events", json=payload, headers=headers)
    assert created.status_code == 201
    assert created.json()["event_datetime"] == "2030-01-01T10:00:00Z"


def test_invalid_ticket_quantities_rejected(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(), headers=admin).json()
    for tickets in [0, -1, 1.5]:
        response = client.post(f"/api/events/{event['id']}/book", json={"tickets": tickets}, headers=customer)
        assert response.status_code == 422
    assert client.get("/api/events").json()[0]["available_seats"] == 10


def test_insufficient_seats_does_not_change_availability(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(seats=1), headers=admin).json()
    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=customer)
    assert response.status_code == 409
    assert client.get("/api/events").json()[0]["available_seats"] == 1


def test_my_bookings_and_cancellation_restore_seats(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(seats=8), headers=admin).json()
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 3}, headers=customer).json()
    mine = client.get("/api/bookings/me", headers=customer)
    assert mine.status_code == 200 and len(mine.json()) == 1
    cancelled = client.post(f"/api/bookings/{booking['id']}/cancel", headers=customer)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert client.get("/api/events").json()[0]["available_seats"] == 8


def test_cannot_cancel_twice(client, admin_token, customer_token):
    admin = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(), headers=admin).json()
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=customer).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=customer).status_code == 200
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=customer).status_code == 409


def test_booking_requires_authentication(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    event = client.post("/api/events", json=event_payload(), headers=headers).json()
    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1})
    assert response.status_code == 401


def test_past_event_rejected(client, admin_token):
    payload = event_payload()
    payload["event_datetime"] = "2020-01-01T10:00:00Z"
    response = client.post("/api/events", json=payload, headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 422


def test_whitespace_event_code_rejected(client, admin_token):
    payload = event_payload(code="   ")
    response = client.post("/api/events", json=payload, headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 422


def test_unsupported_category_rejected(client, admin_token):
    payload = event_payload()
    payload["category"] = "festival"
    response = client.post("/api/events", json=payload, headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 422


def test_whitespace_customer_name_rejected(client):
    response = client.post("/api/auth/register", json={
        "name": "   ", "email": "blank@example.com", "password": "Password123!"
    })
    assert response.status_code == 422


def test_invalid_event_update_and_availability(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    event = client.post("/api/events", json=event_payload(seats=7, price=99.95), headers=headers).json()
    assert client.put(f"/api/events/{event['id']}", json={"name": None}, headers=headers).status_code == 422
    updated = client.put(f"/api/events/{event['id']}", json={"name": "Updated Name", "available_seats": 1}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["available_seats"] == 7


def test_expired_jwt_rejected(client, db_session):
    from app.models import User
    from app.security import create_access_token, hash_password
    import jwt
    from datetime import datetime, timedelta, timezone
    from app.config import settings

    user = User(name="Expired", email="expired@example.com", hashed_password=hash_password("Password123!"), role="customer")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    expired = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.secret_key,
        algorithm="HS256",
    )
    response = client.get("/api/bookings/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401


def test_decimal_booking_total(client, admin_token, customer_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    customer = {"Authorization": f"Bearer {customer_token}"}
    event = client.post("/api/events", json=event_payload(seats=5, price=19.95), headers=headers).json()
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 3}, headers=customer)
    assert booking.status_code == 201
    assert booking.json()["total_price"] == 59.85
