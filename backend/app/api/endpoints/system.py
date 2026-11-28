from fastapi import APIRouter
from app.services.orchestrator import AnalysisOrchestrator
from app.core.config import settings

router = APIRouter()
orchestrator = AnalysisOrchestrator()

@router.get("/health")
def health_check():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "analyzers": {
            "python_ast": True,
            "ruff": orchestrator.ruff_analyzer.available,
            "quality_rules": True,
            "ai_heuristics": True
        },
        "ai_provider": {
            "configured": orchestrator.ai_engine.gemini_provider.is_available(),
            "model": settings.GEMINI_MODEL if orchestrator.ai_engine.gemini_provider.is_available() else "No configurado (Modo local)"
        }
    }

@router.get("/capabilities")
def get_capabilities():
    return {
        "supported_languages": [
            {"language": "Python", "level": "Completo (AST + Ruff + Seguridad + Calidad + IA)", "status": "activo"},
            {"language": "JavaScript", "level": "Reglas de Calidad + Seguridad + IA", "status": "activo"},
            {"language": "TypeScript", "level": "Reglas de Calidad + Seguridad + IA", "status": "activo"},
            {"language": "SQL / Java", "level": "Seguridad léxica básica + IA", "status": "experimental"}
        ],
        "detection_modules": [
            {"id": "ai_indicators", "name": "Detección de Indicios de IA", "description": "Sistema híbrido de patrones estilísticos y evaluación LLM."},
            {"id": "syntax_errors", "name": "Detección de Errores", "description": "AST y linters reales para sintaxis, variables indefinidas y tipos."},
            {"id": "bad_practices", "name": "Malas Prácticas y Calidad", "description": "Complejidad ciclomática, duplicación, longitud y anidamiento."},
            {"id": "security", "name": "Auditoría de Seguridad", "description": "Inyección SQL, eval() y credenciales incrustadas."}
        ]
    }
