from datetime import datetime, timedelta, timezone
import pytest
from test_api import event_payload

@pytest.mark.parametrize('field,value', [('name','  '),('venue','  '),('ticket_price',10000000000),('available_seats',True),('available_seats',0)])
def test_invalid_event(client, admin_token, field, value):
    payload = event_payload()
    payload[field] = value
    assert client.post('/api/events', json=payload, headers={'Authorization':f'Bearer {admin_token}'}).status_code == 422

def test_equivalent_timezone(client, admin_token):
    moment = datetime.now(timezone.utc) + timedelta(days=10)
    payload = event_payload()
    payload['event_datetime'] = moment.isoformat()
    event = client.post('/api/events', json=payload, headers={'Authorization':f'Bearer {admin_token}'}).json()
    for zone in (timezone.utc, timezone(timedelta(hours=5,minutes=30))):
        params = {'date_from':(moment-timedelta(minutes=1)).astimezone(zone).isoformat(), 'date_to':(moment+timedelta(minutes=1)).astimezone(zone).isoformat()}
        assert event['id'] in [e['id'] for e in client.get('/api/events/search',params=params).json()]

def test_strict_quantities(client, admin_token, customer_token):
    admin={'Authorization':f'Bearer {admin_token}'}
    customer={'Authorization':f'Bearer {customer_token}'}
    event=client.post('/api/events',json=event_payload(),headers=admin).json()
    for value in (True,False,1.5,0,-1,'2'):
        assert client.post(f"/api/events/{event['id']}/book",json={'tickets':value},headers=customer).status_code==422
        assert client.post(f"/api/events/{event['id']}/add-seats",json={'seats':value},headers=admin).status_code==422
    result=client.post(f"/api/events/{event['id']}/add-seats",json={'seats':3},headers=admin)
    assert result.json()['available_seats']==13
