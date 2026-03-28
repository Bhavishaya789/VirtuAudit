"""
inference.py — Required by Hugging Face Spaces Docker SDK.
This file serves as the entry point reference.
Actual server is started via Dockerfile CMD (uvicorn app:app).
"""
from app import app
