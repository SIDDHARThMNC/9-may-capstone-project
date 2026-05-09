import pytest
import pytest_asyncio
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient, ASGITransport
from mongomock_motor import AsyncMongoMockClient

import app.database as db_module

TEST_DB_NAME = "expense_tracker_pytest_isolated"

# Single shared mock client — we clear collections before each test
_mock_client = AsyncMongoMockClient()


@pytest_asyncio.fixture
async def clean_db():
    """Wipe collections before every test for full isolation."""
    test_db = _mock_client[TEST_DB_NAME]

    # Clear before test
    await test_db["expenses"].drop()
    await test_db["logs"].drop()

    # Patch the database module
    db_module.client = _mock_client
    db_module.get_database = lambda: test_db

    yield test_db

    # Clear after test too
    await test_db["expenses"].drop()
    await test_db["logs"].drop()


@pytest_asyncio.fixture
async def client(clean_db):
    """Async HTTP test client backed by fresh in-memory MongoDB."""
    with patch("app.database.connect_db", new_callable=AsyncMock), \
         patch("app.database.close_db", new_callable=AsyncMock), \
         patch("app.middleware.logging_middleware.get_database",
               side_effect=db_module.get_database):

        from app.main import app
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
            yield ac
