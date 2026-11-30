def test_sentiment_endpoint_calls_model_and_returns_prediction(client, monkeypatch):
    from portfolio.services import ml_demo

    monkeypatch.setattr(
        ml_demo,
        "_classifier",
        lambda: lambda text, truncation: [{"label": "POSITIVE", "score": 0.99}],
    )
    response = client.post("/api/demo/sentiment", data={"csrf_token": client.cookies["csrf_token"], "text": "A great experience"})
    assert response.status_code == 200
    assert response.json() == {"label": "POSITIVE", "score": 0.99}


def test_sentiment_endpoint_validates_input(client):
    response = client.post("/api/demo/sentiment", data={"csrf_token": client.cookies["csrf_token"], "text": "  "})
    assert response.status_code == 422


def test_home_explains_browser_model_setup(client):
    response = client.get("/")
    assert response.status_code == 200
    page = " ".join(response.text.split())
    assert "Try the interactive model" in page
    assert "about 18 MB on first use" in page
    assert "compact model downloads the first time you" in page
    assert "/static/js/sentiment-demo.js" in response.text
