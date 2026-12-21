import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import complaints, lookups, routes

app = FastAPI(title="Zabıta Rota – Tekrar Eden Şikayet Yönetimi API", version="1.0.0")

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(lookups.router, prefix="/api")
app.include_router(complaints.router, prefix="/api")
app.include_router(routes.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}
