# Exemplo de teste para a API (executável com pytest)
import pytest
from fastapi.testclient import TestClient
import sys
sys.path.append('backend')
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
