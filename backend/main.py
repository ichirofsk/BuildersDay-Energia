"""Ponto de entrada do deploy: uvicorn backend.main:app (a partir da raiz do repo)."""
from .app.main import app  # noqa: F401
