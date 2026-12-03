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
    assert any("Artificial Intelligence and Machine Learning" in p["disciplines"] for p in response.json()["projects"])


def test_projects_api_keeps_legacy_category_label_alias(client):
    response = client.get("/api/projects?tag=AI%2FML%20Engineering")
    assert response.status_code == 200
    assert response.json()["count"] > 0
    assert all(
        "Artificial Intelligence and Machine Learning" in project["disciplines"]
        for project in response.json()["projects"]
    )
