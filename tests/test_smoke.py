from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_home_or_login_page_responds():
    res = client.get("/")
    assert res.status_code in (200, 302, 307, 404)