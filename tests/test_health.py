from fastapi.testclient import TestClient


def test_health_endpoint(test_client: TestClient) -> None:
    """Test /health endpoint returns healthy status.

    Verifies:
    - Endpoint returns 200 OK
    - Response contains correct JSON structure
    - Status is "healthy"
    """
    # Act
    response = test_client.get("/health")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_health_endpoint_structure(test_client: TestClient) -> None:
    """Test /health endpoint response has required fields.

    Verifies the response structure matches expected schema.
    """
    # Act
    response = test_client.get("/health")
    data = response.json()

    # Assert
    assert "status" in data
    assert isinstance(data["status"], str)
    assert data["status"] == "healthy"
