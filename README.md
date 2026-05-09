# 💰 Smart Expense Tracker API

A lightweight backend REST API built with **FastAPI** and **MongoDB** to track personal expenses.

## 🚀 Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI (Python 3.12) |
| Database | MongoDB (via Motor async driver) |
| Containerization | Docker + Docker Compose |
| Testing | Pytest + pytest-asyncio + HTTPX |
| CI/CD | GitHub Actions |
| API Docs | Swagger UI (auto-generated) |

---

## 📁 Project Structure

```
smart-expense-tracker/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Environment settings
│   ├── database.py          # MongoDB connection
│   ├── models/
│   │   ├── expense.py       # Pydantic models
│   │   └── log.py           # Log model
│   ├── routes/
│   │   ├── expenses.py      # Expense API routes
│   │   └── logs.py          # Logs API routes
│   ├── services/
│   │   └── expense_service.py  # Business logic
│   ├── middleware/
│   │   └── logging_middleware.py  # Request logger → MongoDB
│   └── utils/
│       └── csv_parser.py    # CSV parsing utility
├── tests/
│   ├── conftest.py          # Test fixtures
│   ├── test_expenses.py     # API integration tests
│   └── test_csv_parser.py   # Unit tests for CSV parser
├── postman/
│   ├── Smart-Expense-Tracker.postman_collection.json
│   └── sample_expenses.csv
├── logs/                    # Log files (auto-created)
├── uploads/                 # CSV uploads (auto-created)
├── .github/workflows/
│   └── ci-cd.yml            # GitHub Actions CI/CD
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
└── .env.example
```

---

## ⚡ Quick Start

### Option 1: Run with Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/smart-expense-tracker.git
cd smart-expense-tracker

# Start all services (API + MongoDB + Mongo Express)
docker compose up -d

# API available at:  http://localhost:8000
# Swagger UI at:     http://localhost:8000/docs
# Mongo Express at:  http://localhost:8081  (admin / admin123)
```

### Option 2: Run Locally

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 2. Install dependencies
pip install -r requirements-dev.txt

# 3. Create .env file
copy .env.example .env

# 4. Make sure MongoDB is running locally on port 27017

# 5. Create required directories
mkdir logs uploads

# 6. Start the server
uvicorn app.main:app --reload --port 8000
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/expenses` | Create expense |
| GET | `/api/expenses` | Get all expenses (paginated + filtered) |
| GET | `/api/expenses/stats` | Get statistics |
| GET | `/api/expenses/{id}` | Get expense by ID |
| PUT | `/api/expenses/{id}` | Update expense |
| DELETE | `/api/expenses/{id}` | Delete expense |
| POST | `/api/expenses/upload-csv` | Upload CSV file |
| GET | `/api/logs` | Get request logs |

### Query Parameters for GET /api/expenses

| Param | Type | Description |
|-------|------|-------------|
| `page` | int | Page number (default: 1) |
| `limit` | int | Items per page (default: 10, max: 100) |
| `category` | string | Filter by category |
| `search` | string | Search in title |
| `start_date` | datetime | Filter from date |
| `end_date` | datetime | Filter to date |

### Expense Categories
`Food` | `Transport` | `Entertainment` | `Health` | `Shopping` | `Bills` | `Other`

---

## 📊 CSV Upload Format

```csv
title,amount,category,description,date
Grocery Shopping,850.00,Food,Weekly groceries,2024-01-15
Metro Card,500.00,Transport,,2024-01-16
```

- `title` and `amount` are **required**
- `category` defaults to `Other` if invalid/missing
- `date` supports formats: `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`

---

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_expenses.py -v
pytest tests/test_csv_parser.py -v

# Run with coverage
pip install pytest-cov
pytest --cov=app --cov-report=html
```

> **Note:** Tests use a separate `expense_tracker_test` database and clean up after each test.

---

## 🐳 Docker Commands

```bash
# Build image
docker build -t smart-expense-tracker .

# Start all services
docker compose up -d

# View logs
docker compose logs -f app

# Stop all services
docker compose down

# Stop and remove volumes
docker compose down -v
```

---

## 🔄 CI/CD Pipeline (GitHub Actions)

The pipeline runs on every push to `main` or `develop`:

1. **Test Job** — Spins up MongoDB service, runs all pytest tests
2. **Build & Push** — Builds Docker image, pushes to GitHub Container Registry (on `main` only)
3. **Deploy** — SSH deploy to production server (on `main` only)

### Required GitHub Secrets

| Secret | Description |
|--------|-------------|
| `DEPLOY_HOST` | Production server IP/hostname |
| `DEPLOY_USER` | SSH username |
| `DEPLOY_SSH_KEY` | Private SSH key |

---

## 📮 Postman

1. Open Postman
2. Import `postman/Smart-Expense-Tracker.postman_collection.json`
3. Set `base_url` variable to `http://localhost:8000`
4. Run requests in order — `expense_id` is auto-captured from Create response

---

## 📝 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `DB_NAME` | `expense_tracker` | Database name |
| `APP_ENV` | `development` | Environment |
| `PORT` | `8000` | Server port |
| `LOG_LEVEL` | `INFO` | Logging level |

---

## 📖 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
