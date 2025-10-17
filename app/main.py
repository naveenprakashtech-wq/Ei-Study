from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .core.config import settings
from .db.session import init_db
from .api.routes.health import router as health_router
from .api.routes.auth import router as auth_router
from .api.routes.inference import router as inference_router
from .api.routes.feedback import router as feedback_router
from .api.routes.evaluation import router as evaluation_router
import os


def create_app() -> FastAPI:
    app = FastAPI(title="Medical Image Analysis API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    os.makedirs(settings.STORAGE_UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.STORAGE_RESULTS_DIR, exist_ok=True)

    init_db()

    app.include_router(health_router, prefix="/api")
    app.include_router(auth_router, prefix="/api")
    app.include_router(inference_router, prefix="/api")
    app.include_router(feedback_router, prefix="/api")
    app.include_router(evaluation_router, prefix="/api")

    app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")
    # Expose storage directories for serving generated artifacts and uploaded files
    app.mount("/results", StaticFiles(directory=str(settings.STORAGE_RESULTS_DIR)), name="results")
    app.mount("/uploads", StaticFiles(directory=str(settings.STORAGE_UPLOAD_DIR)), name="uploads")

    templates = Jinja2Templates(directory=str(settings.TEMPLATES_DIR))
    app.state.templates = templates

    @app.get("/", include_in_schema=False)
    async def index(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})

    return app


app = create_app()
