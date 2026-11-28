from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import analysis, system, demos
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="CodeAudit AI - Plataforma inteligente y estática de auditoría de código fuente."
)

# CORS seguro y controlado
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Para desarrollo local fluido entre Vite (5173) y FastAPI (8000)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir Routers
app.include_router(system.router, prefix=settings.API_PREFIX, tags=["Sistema"])
app.include_router(demos.router, prefix=settings.API_PREFIX, tags=["Casos de Demostración"])
app.include_router(analysis.router, prefix=settings.API_PREFIX, tags=["Auditoría"])

@app.get("/")
def root():
    return {
        "message": "Bienvenido a CodeAudit AI API",
        "docs": "/docs",
        "status": "online"
    }
