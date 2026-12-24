from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.auth import router as auth_router
from app.api.configuration import router as configuration_router
from app.api.evidence import router as evidence_router
from app.api.health import router as health_router
from app.api.intelligence import router as intelligence_router
from app.api.scanning import router as scanning_router
from app.config.database import engine
from app.config.settings import CORS_ORIGINS, ensure_local_directories
from app.models import Base


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_local_directories()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="CyberPatrol AI Local API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])
app.include_router(auth_router)
app.include_router(configuration_router)
app.include_router(evidence_router)
app.include_router(intelligence_router)
app.include_router(scanning_router)
app.include_router(health_router)
