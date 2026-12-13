from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event as sqlalchemy_event
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import create_access_token, hash_password
from test_api import event_payload


def test_concurrent_inventory(tmp_path):
    engine = create_engine(f'sqlite:///{tmp_path / "inventory.db"}', connect_args={'check_same_thread':False})
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)
    with Session() as db:
        users = [User(name=f'Test {i}',email=f'test{i}@example.com',hashed_password=hash_password('synthetic-test-password'),role=role) for i,role in enumerate(['admin','customer','customer'])]
        db.add_all(users); db.commit()
        headers = [{'Authorization':f'Bearer {create_access_token(str(u.id))}'} for u in users]
    def override():
        with Session() as db:
            yield db
    app.dependency_overrides[get_db]=override
    try:
        with TestClient(app) as client:
            eid=client.post('/api/events',json=event_payload(seats=1),headers=headers[0]).json()['id']
            def parallel(calls):
                barrier=Barrier(len(calls))
                def run(call):
                    barrier.wait(timeout=10)
                    return client.post(*call[0],**call[1])
                with ThreadPoolExecutor(max_workers=len(calls)) as pool:
                    return list(pool.map(run,calls))
            def book(i): return ((f'/api/events/{eid}/book',),{'json':{'tickets':1},'headers':headers[i]})
            results=parallel([book(1),book(2)])
            assert sorted(r.status_code for r in results)==[201,409]
            winner=next((i+1,r.json()['id']) for i,r in enumerate(results) if r.status_code==201)
            cancel=((f'/api/bookings/{winner[1]}/cancel',),{'headers':headers[winner[0]]})
            assert sorted(r.status_code for r in parallel([cancel,cancel]))==[200,409]
            add=((f'/api/events/{eid}/add-seats',),{'json':{'seats':5},'headers':headers[0]})
            assert sorted(r.status_code for r in parallel([add,book(1)]))==[200,201]
            assert client.get('/api/events').json()[0]['available_seats']==5
    finally:
        app.dependency_overrides.clear(); engine.dispose()
