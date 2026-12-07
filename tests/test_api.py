from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_composition_atlas_endpoint_has_110_cards():
    response = client.get("/api/v1/knowledge/composition-frames")
    assert response.status_code == 200
    assert response.json()["count"] == 110

def test_composition_card_not_found():
    assert client.get("/api/v1/knowledge/composition-frames/CF-999").status_code == 404

def test_platform_endpoint():
    response = client.get("/api/v1/knowledge/platforms")
    assert response.status_code == 200
    assert response.json()["count"] >= 7

def test_prompt_request_validation():
    response = client.post("/api/v1/prompts/generate", json={"idea": "x"})
    assert response.status_code == 422
