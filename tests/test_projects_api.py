def test_projects_api_returns_validated_content(client):
    response = client.get("/api/projects?tag=data")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] > 0
    assert all("Data Analysis" in item["disciplines"] for item in payload["projects"])
    assert all("title" in item for item in payload["projects"])


def test_projects_api_can_filter_ml_alias(client):
    response = client.get("/api/projects?tag=ml")
    assert response.status_code == 200
    assert any("AI/ML Engineering" in p["disciplines"] for p in response.json()["projects"])
