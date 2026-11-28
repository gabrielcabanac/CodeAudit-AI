from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Optional
import zipfile
import io
import os
from app.services.orchestrator import AnalysisOrchestrator
from app.models.schemas import AuditReport
from app.core.config import settings

router = APIRouter()
orchestrator = AnalysisOrchestrator()

class CodeSnippetRequest(BaseModel):
    code: str
    language: str = "python"
    filename: Optional[str] = "snippet.py"

@router.post("/analyze/code", response_model=AuditReport)
async def analyze_code_snippet(request: CodeSnippetRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="El código fuente no puede estar vacío.")
    if len(request.code) > settings.MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="El fragmento de código excede el límite permitido de 5MB.")
    
    report = orchestrator.analyze_single_snippet(
        code=request.code,
        language=request.language,
        filename=request.filename or "snippet.py"
    )
    return report

@router.post("/analyze/files", response_model=AuditReport)
async def analyze_files(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No se enviaron archivos para analizar.")
    if len(files) > settings.MAX_PROJECT_FILES:
        raise HTTPException(status_code=400, detail=f"Máximo permitido de {settings.MAX_PROJECT_FILES} archivos.")

    file_contents = []
    for f in files:
        content_bytes = await f.read()
        if len(content_bytes) > settings.MAX_FILE_SIZE_BYTES:
            continue
        try:
            text = content_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text = content_bytes.decode("latin-1")
            except Exception:
                continue

        ext = os.path.splitext(f.filename)[1].lower()
        lang = "python" if ext in [".py"] else "javascript" if ext in [".js", ".jsx"] else "typescript" if ext in [".ts", ".tsx"] else "generic"
        file_contents.append((f.filename, text, lang))

    if not file_contents:
        raise HTTPException(status_code=400, detail="Ninguno de los archivos contiene texto válido o soportado.")

    return orchestrator.analyze_multi_files(file_contents, project_name="Archivos Seleccionados")

@router.post("/analyze/project", response_model=AuditReport)
async def analyze_project_zip(file: UploadFile = File(...)):
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="El archivo proporcionado debe ser un archivo ZIP.")

    zip_bytes = await file.read()
    if len(zip_bytes) > 20 * 1024 * 1024: # 20MB max zip
        raise HTTPException(status_code=400, detail="El archivo ZIP supera el límite de 20MB.")

    # Exclusiones de seguridad obligatorias
    EXCLUDED_DIRS = {
        "node_modules", ".git", "dist", "build", ".venv", "venv", "__pycache__",
        ".idea", ".vscode", "coverage", ".pytest_cache"
    }
    EXCLUDED_EXTS = {
        ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".tar", ".gz",
        ".exe", ".dll", ".so", ".bin", ".env", ".pem", ".key", ".crt", ".pfx"
    }
    SUPPORTED_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".sql", ".java"}

    file_contents = []
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as z:
            for zip_info in z.infolist():
                # 1. Protección contra Zip Slip
                norm_path = os.path.normpath(zip_info.filename)
                if norm_path.startswith("..") or os.path.isabs(norm_path):
                    continue # Ignorar rutas sospechosas

                # 2. Ignorar directorios
                if zip_info.is_dir():
                    continue

                # 3. Validar partes de ruta y exclusiones
                parts = norm_path.split(os.sep)
                if any(part in EXCLUDED_DIRS for part in parts):
                    continue

                fname = os.path.basename(norm_path)
                ext = os.path.splitext(fname)[1].lower()

                if ext in EXCLUDED_EXTS or ext not in SUPPORTED_EXTS:
                    continue

                if zip_info.file_size > settings.MAX_FILE_SIZE_BYTES:
                    continue

                # Leer contenido seguro
                with z.open(zip_info) as f:
                    raw = f.read(settings.MAX_FILE_SIZE_BYTES)
                    try:
                        text = raw.decode("utf-8")
                    except UnicodeDecodeError:
                        try:
                            text = raw.decode("latin-1")
                        except Exception:
                            continue

                    lang = "python" if ext == ".py" else "javascript" if ext in [".js", ".jsx"] else "typescript" if ext in [".ts", ".tsx"] else "generic"
                    file_contents.append((norm_path, text, lang))

                if len(file_contents) >= settings.MAX_PROJECT_FILES:
                    break

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Archivo ZIP corrupto o inválido.")

    if not file_contents:
        raise HTTPException(status_code=400, detail="No se encontraron archivos de código fuente válidos para analizar en el ZIP.")

    return orchestrator.analyze_multi_files(file_contents, project_name=file.filename)
