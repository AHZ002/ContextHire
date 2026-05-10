from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import check_db_connection


# --- Lifespan: runs startup and shutdown logic ---
# Modern FastAPI uses lifespan instead of deprecated @app.on_event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    print(f"Starting {settings.APP_NAME} in {settings.ENVIRONMENT} mode...")

    # Verify database connection before accepting any traffic
    db_ok = await check_db_connection()
    if not db_ok:
        raise RuntimeError("Cannot connect to database. Check DATABASE_URL in .env")

    print("Startup complete. Ready to accept requests.")
    yield

    # --- Shutdown ---
    print(f"{settings.APP_NAME} shutting down...")


# --- FastAPI app instance ---
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Agentic AI-powered technical screening platform",
    # Disable docs in production — no need to expose schema publicly
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url=None,
    lifespan=lifespan,
)


# --- CORS Middleware ---
# Allows the Next.js frontend (Vercel) to call this API
# In development we allow all origins for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.ENVIRONMENT == "development" else ["https://your-app.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Health Check Route ---
# Used to verify the API and database are both alive
# Safe to call without authentication
@app.get("/health", tags=["Health"])
async def health_check():
    db_ok = await check_db_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "database": "connected" if db_ok else "unreachable",
    }


# --- Root Route ---
@app.get("/", tags=["Health"])
async def root():
    return {"message": f"Welcome to {settings.APP_NAME} API"}