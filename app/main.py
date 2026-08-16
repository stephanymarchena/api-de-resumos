from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import resumo


app = FastAPI(
    title="Fic Resumo API",
    description="API para gerar resumos e análise de sentimento de capítulos de fanfics.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(resumo.router)

@app.get("/")
def olar_olar():
    return{"message": "Api no ar :D"}