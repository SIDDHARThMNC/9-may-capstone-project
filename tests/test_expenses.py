import pytest
import io


# ─── Health ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# ─── Create Expense ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_expense(client):
    payload = {
        "title": "Lunch",
        "amount": 150.0,
        "category": "Food",
        "description": "Office lunch",
    }
    response = await client.post("/api/expenses", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["title"] == "Lunch"
    assert data["data"]["amount"] == 150.0
    assert data["data"]["category"] == "Food"


@pytest.mark.asyncio
async def test_create_expense_missing_title(client):
    payload = {"amount": 100.0}
    response = await client.post("/api/expenses", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_expense_negative_amount(client):
    payload = {"title": "Test", "amount": -50.0}
    response = await client.post("/api/expenses", json=payload)
    assert response.status_code == 422


# ─── Get All Expenses ────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_all_expenses_empty(client):
    response = await client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    # DB is isolated — should be empty
    assert data["data"] == []
    assert data["pagination"]["total"] == 0


@pytest.mark.asyncio
async def test_get_all_expenses_with_data(client):
    await client.post("/api/expenses", json={"title": "Bus", "amount": 20.0, "category": "Transport"})
    await client.post("/api/expenses", json={"title": "Movie", "amount": 300.0, "category": "Entertainment"})

    response = await client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    # Exactly 2 inserted in this test (isolated DB)
    assert data["pagination"]["total"] == 2


@pytest.mark.asyncio
async def test_get_expenses_filter_by_category(client):
    await client.post("/api/expenses", json={"title": "Groceries", "amount": 500.0, "category": "Food"})
    await client.post("/api/expenses", json={"title": "Taxi", "amount": 80.0, "category": "Transport"})

    response = await client.get("/api/expenses?category=Food")
    assert response.status_code == 200
    data = response.json()
    assert all(e["category"] == "Food" for e in data["data"])


@pytest.mark.asyncio
async def test_get_expenses_search(client):
    await client.post("/api/expenses", json={"title": "Coffee Shop", "amount": 60.0})
    await client.post("/api/expenses", json={"title": "Gym Membership", "amount": 1200.0})

    response = await client.get("/api/expenses?search=coffee")
    assert response.status_code == 200
    data = response.json()
    # Only 1 "Coffee" item inserted in this isolated test
    assert len(data["data"]) == 1
    assert "Coffee" in data["data"][0]["title"]


# ─── Get Single Expense ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_expense_by_id(client):
    create_resp = await client.post(
        "/api/expenses", json={"title": "Dinner", "amount": 400.0}
    )
    expense_id = create_resp.json()["data"]["id"]

    response = await client.get(f"/api/expenses/{expense_id}")
    assert response.status_code == 200
    assert response.json()["data"]["id"] == expense_id


@pytest.mark.asyncio
async def test_get_expense_not_found(client):
    response = await client.get("/api/expenses/000000000000000000000000")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_expense_invalid_id(client):
    response = await client.get("/api/expenses/invalid-id")
    assert response.status_code == 404


# ─── Update Expense ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_update_expense(client):
    create_resp = await client.post(
        "/api/expenses", json={"title": "Old Title", "amount": 100.0}
    )
    expense_id = create_resp.json()["data"]["id"]

    response = await client.put(
        f"/api/expenses/{expense_id}", json={"title": "New Title", "amount": 200.0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["title"] == "New Title"
    assert data["data"]["amount"] == 200.0


@pytest.mark.asyncio
async def test_update_expense_not_found(client):
    response = await client.put(
        "/api/expenses/000000000000000000000000", json={"title": "X"}
    )
    assert response.status_code == 404


# ─── Delete Expense ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_delete_expense(client):
    create_resp = await client.post(
        "/api/expenses", json={"title": "To Delete", "amount": 50.0}
    )
    expense_id = create_resp.json()["data"]["id"]

    response = await client.delete(f"/api/expenses/{expense_id}")
    assert response.status_code == 200
    assert response.json()["success"] is True

    # Verify it's gone
    get_resp = await client.get(f"/api/expenses/{expense_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_expense_not_found(client):
    response = await client.delete("/api/expenses/000000000000000000000000")
    assert response.status_code == 404


# ─── Stats ───────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_stats(client):
    await client.post("/api/expenses", json={"title": "Food1", "amount": 100.0, "category": "Food"})
    await client.post("/api/expenses", json={"title": "Food2", "amount": 200.0, "category": "Food"})
    await client.post("/api/expenses", json={"title": "Bus", "amount": 50.0, "category": "Transport"})

    response = await client.get("/api/expenses/stats")
    assert response.status_code == 200
    data = response.json()["data"]
    # Exactly 3 inserted in this isolated test
    assert data["total_expenses"] == 3
    assert data["total_amount"] == 350.0


# ─── CSV Upload ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_upload_csv_valid(client):
    csv_content = (
        "title,amount,category,description,date\n"
        "Groceries,500,Food,Weekly groceries,2024-01-15\n"
        "Bus Pass,200,Transport,,2024-01-16\n"
        "Netflix,499,Entertainment,Monthly sub,2024-01-17\n"
    )
    files = {"file": ("expenses.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    response = await client.post("/api/expenses/upload-csv", files=files)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["inserted"] == 3


@pytest.mark.asyncio
async def test_upload_csv_invalid_rows(client):
    csv_content = (
        "title,amount,category\n"
        "Valid Item,100,Food\n"
        ",abc,Food\n"  # missing title, invalid amount
    )
    files = {"file": ("expenses.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    response = await client.post("/api/expenses/upload-csv", files=files)
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["inserted"] == 1
    assert len(data["data"]["parse_errors"]) == 1


@pytest.mark.asyncio
async def test_upload_non_csv_file(client):
    files = {"file": ("data.txt", io.BytesIO(b"some text"), "text/plain")}
    response = await client.post("/api/expenses/upload-csv", files=files)
    assert response.status_code == 400


# ─── Pagination ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_pagination(client):
    for i in range(15):
        await client.post("/api/expenses", json={"title": f"Expense {i}", "amount": float(i + 1)})

    response = await client.get("/api/expenses?page=1&limit=10")
    assert response.status_code == 200
    data = response.json()
    # Exactly 15 inserted in this isolated test
    assert len(data["data"]) == 10
    assert data["pagination"]["total"] == 15
    assert data["pagination"]["pages"] == 2

    response2 = await client.get("/api/expenses?page=2&limit=10")
    assert len(response2.json()["data"]) == 5
