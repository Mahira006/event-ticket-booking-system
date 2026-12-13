from datetime import datetime, timedelta, timezone
from app.models import Event
from test_api import event_payload


def test_admin_login_and_invalid_password(client, admin_token):
    response = client.post('/api/auth/login', json={'email':'admin@test.com','password':'AdminPass123!'})
    assert response.status_code == 200
    assert response.json()['user']['role'] == 'admin'
    response = client.post('/api/auth/login', json={'email':'admin@test.com','password':'incorrect-test-password'})
    assert response.status_code == 401
    assert response.json()['detail'] == 'Incorrect email or password'


def test_cancellation_after_start_preserves_inventory(client, db_session, admin_token, customer_token):
    admin = {'Authorization': f'Bearer {admin_token}'}
    customer = {'Authorization': f'Bearer {customer_token}'}
    event = client.post('/api/events', json=event_payload(), headers=admin).json()
    booking = client.post(f"/api/events/{event['id']}/book", json={'tickets':2}, headers=customer).json()
    stored = db_session.get(Event, event['id'])
    stored.event_datetime = datetime.now(timezone.utc) - timedelta(minutes=1)
    db_session.commit()
    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=customer)
    assert response.status_code == 400
    db_session.refresh(stored)
    assert stored.available_seats == 8
    assert client.get('/api/bookings/me', headers=customer).json()[0]['status'] == 'confirmed'
