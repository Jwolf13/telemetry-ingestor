# src/telemetry/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from .db import Base, engine
from .api import router

def create_app() -> FastAPI:
    # Create DB tables on startup
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Telemetry Ingestor", version="1.0.0")

    # CORS (open for demo; lock down in prod)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Friendly landing page
    @app.get("/", include_in_schema=False)
    def index():
        return RedirectResponse(url="/docs")

    # Mount all API routes (/auth/*, /telemetry/*)
    app.include_router(router)

    return app

# ASGI entrypoint for uvicorn
app = create_app()
