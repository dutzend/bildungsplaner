# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .api.routes import (
    auth,
    verfuegbarkeit,
    teamleiter,
    zentrale,
    konflikte,
    stundenplan,
    stammdaten,
)

settings = get_settings()

app = FastAPI(
    title="Bildungsplaner API",
    description="Planungssoftware für Bildungseinrichtungen",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routen registrieren ──────────────────────────
app.include_router(auth.router)
app.include_router(verfuegbarkeit.router)
app.include_router(teamleiter.router)
app.include_router(zentrale.router)
app.include_router(konflikte.router)
app.include_router(stundenplan.router)
app.include_router(stammdaten.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}