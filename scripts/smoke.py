from fastapi.testclient import TestClient
from src.main import app

with TestClient(app) as client:
    response = client.get("/")
    response.raise_for_status()
    if response.json().get("status") != "running":
        raise SystemExit("Unexpected health response")
