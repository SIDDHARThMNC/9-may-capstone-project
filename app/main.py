from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.database import connect_db, close_db
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.routes.expenses import router as expense_router
from app.routes.logs import router as log_router


# ─── Lifespan (startup / shutdown) ──────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


# ─── App factory ────────────────────────────────────────────────────────────

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A lightweight backend to track personal expenses with CSV upload, stats, and MongoDB logging.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging → MongoDB
app.add_middleware(RequestLoggingMiddleware)

# Routers
app.include_router(expense_router)
app.include_router(log_router)


# ─── Health check ────────────────────────────────────────────────────────────

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "Smart Expense Tracker API"}


# ─── Global exception handler ────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": str(exc)},
    )
