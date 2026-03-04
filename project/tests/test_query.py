import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock
from app.main import app


@pytest.mark.asyncio
async def test_query_requires_api_key():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/query", json={"question": "What is this about?"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_query_empty_question():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/query",
            headers={"X-API-Key": "dev-secret"},
            json={"question": "   "},
        )
    assert response.status_code == 200
    assert "error" in response.json()


@pytest.mark.asyncio
async def test_query_returns_cached_answer():
    with patch("app.api.query.get_cached_answer", new=AsyncMock(return_value="Cached answer")):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/query",
                headers={"X-API-Key": "dev-secret"},
                json={"question": "What is the document about?"},
            )
    assert response.status_code == 200
    data = response.json()
    assert data["cached"] is True
    assert data["answer"] == "Cached answer"
