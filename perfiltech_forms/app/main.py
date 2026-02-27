import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .database import Base, engine
from .routers import admin, forms, responses

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Perfiltech Forms Engine (PFE)")
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "pfe-secret-key-change-me"))

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(forms.router, tags=["forms"])
app.include_router(responses.router, tags=["responses"])


@app.get("/")
def root():
    return {"message": "Perfiltech Forms Engine ativo"}
