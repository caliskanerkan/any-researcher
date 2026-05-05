from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from routes.health import router as health_router
from routes.research import router as research_router

app = FastAPI(title="any-researcher API")

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(research_router)
