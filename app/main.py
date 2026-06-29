from fastapi import FastAPI

from app.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.weather import router as weather_router

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="FastAPI Task",
    version="1.0.0",
    description=(
        "A production-ready FastAPI application featuring user authentication "
        "(signup/login with JWT) and a public 7-day weather forecast endpoint "
        "powered by the Open-Meteo API."
    ),
)

# ---------------------------------------------------------------------------
# Database initialisation
# Auto-creates all tables if they don't exist — no Alembic migration needed
# ---------------------------------------------------------------------------

Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(auth_router)
app.include_router(weather_router)


# ---------------------------------------------------------------------------
# Root health-check route
# ---------------------------------------------------------------------------

@app.get("/", tags=["Health"], summary="API health check")
def root():
    """Return a simple confirmation that the API is running."""
    return {"message": "FastAPI Task API is running", "docs": "/docs"}
