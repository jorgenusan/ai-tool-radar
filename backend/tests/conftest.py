from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from db.client import get_db
from main import app


class DummyDB:
    """Lightweight DB test double for dependency overrides."""


@pytest.fixture
def dummy_db() -> DummyDB:
    """Return a dummy DB dependency value."""
    return DummyDB()


@pytest_asyncio.fixture
async def client(dummy_db: DummyDB) -> AsyncIterator[AsyncClient]:
    """Return an HTTP client for the FastAPI app with DB dependency override."""

    def _override_get_db() -> DummyDB:
        return dummy_db

    app.dependency_overrides[get_db] = _override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http_client:
        yield http_client
    app.dependency_overrides.clear()
