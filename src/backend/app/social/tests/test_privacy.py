"""A profile_id is the only key the API checks, so a friend's must never reach the browser."""
from uuid import uuid4

from fastapi.testclient import TestClient

from app.deps import get_supabase_admin
from app.main import app
from app.social import service
from app.social.schemas import Friend, Player, Social

client = TestClient(app)
FRIEND_ID = str(uuid4())


def test_a_friends_profile_id_is_not_in_the_social_reply(monkeypatch):
    friend = Friend(profile_id=FRIEND_ID, name="Jun", bee="Tobee", email_hint="jun@...", friendship_id=str(uuid4()))
    board = [Player(name="Jun", bee="Tobee", pollen=500, rank=1, is_me=False)]
    monkeypatch.setattr(service, "get_social", lambda db, pid: Social(pollen=0, leaderboard=board, friends=[friend], incoming=[], sent=[]))
    app.dependency_overrides[get_supabase_admin] = lambda: object()
    try:
        res = client.get("/social", params={"profile_id": str(uuid4())})
    finally:
        app.dependency_overrides.clear()
    assert res.status_code == 200
    assert res.json()["friends"][0]["friendship_id"] == friend.friendship_id
    assert FRIEND_ID not in res.text
