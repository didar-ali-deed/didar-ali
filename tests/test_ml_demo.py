def test_sentiment_endpoint_calls_model_and_returns_prediction(client, monkeypatch):
    from portfolio.services import ml_demo

    monkeypatch.setattr(
        ml_demo,
        "_classifier",
        lambda: lambda text, truncation: [{"label": "POSITIVE", "score": 0.99}],
    )
    response = client.post("/api/demo/sentiment", data={"text": "A great experience"})
    assert response.status_code == 200
    assert response.json() == {"label": "POSITIVE", "score": 0.99}


def test_sentiment_endpoint_validates_input(client):
    response = client.post("/api/demo/sentiment", data={"text": "  "})
    assert response.status_code == 422


def test_home_explains_optional_model_setup(client, monkeypatch):
    import app

    monkeypatch.setattr(app, "is_demo_available", lambda: False)
    response = client.get("/")
    assert response.status_code == 200
    assert "Model runtime isn’t installed" in response.text
    assert "python -m pip install -r requirements-ml.txt" in response.text
    assert "Install requirements-ml.txt to enable the live model demo." not in response.text
