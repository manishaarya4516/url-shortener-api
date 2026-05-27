from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routes.auth import router as auth_router
from app.routes.urls import router as url_router

# create tables on startup (for dev; use alembic in prod)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener API",
    description="A Bitly-like URL shortener built with FastAPI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(url_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
