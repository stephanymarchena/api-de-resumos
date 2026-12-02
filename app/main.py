"""Aplicação FastAPI e interface estática."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.llm.gemini import GeminiProvider
from app.routers import resumo


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    provider = GeminiProvider(
        api_key=settings.api_key.get_secret_value(),
        model=settings.model,
        timeout_seconds=settings.timeout_seconds,
    )
    app.state.provider = provider
    try:
        yield
    finally:
        await provider.close()


app = FastAPI(
    title="Fic Resumo API",
    description="Resumos estruturados e clima emocional de capítulos de fanfics.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(resumo.router)
app.mount(
    "/ler",
    StaticFiles(directory=Path(__file__).resolve().parent / "frontend", html=True),
    name="interface",
)


@app.get("/", tags=["Status"])
def status():
    return {"message": "Api no ar :D"}


@app.get("/frontend", include_in_schema=False)
@app.get("/frontend/", include_in_schema=False)
def interface_antiga():
    return RedirectResponse("/ler/", status_code=307)
