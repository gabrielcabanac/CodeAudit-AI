@echo off
chcp 65001 > nul
echo =====================================================================
echo           CODEAUDIT AI — SISTEMA INTELIGENTE DE AUDITORIA
echo        SI806U - Desarrollo Adaptativo e Integracion de Software
echo                   Universidad Nacional de Ingenieria
echo =====================================================================
echo.

:: 1. Verificacion de requisitos
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python no fue encontrado en el PATH del sistema.
    echo Por favor instale Python 3.10+ y asegurese de marcar "Add Python to PATH".
    pause
    exit /b 1
)

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js no fue encontrado en el PATH del sistema.
    echo Por favor instale Node.js 18+ para ejecutar el frontend.
    pause
    exit /b 1
)

echo [OK] Entorno verificado: Python y Node.js disponibles.
echo.

:: 2. Iniciar Backend FastAPI
echo [1/2] Iniciando Backend FastAPI en http://localhost:8000 ...
start "CodeAudit AI - Backend API" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

:: 3. Iniciar Frontend Vite React
echo [2/2] Iniciando Frontend React en http://localhost:5173 ...
start "CodeAudit AI - Frontend UI" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo =====================================================================
echo  Plataforma iniciada con exito.
echo  - Frontend Web: http://localhost:5173
echo  - Backend API:  http://localhost:8000
echo  - OpenAPI Docs: http://localhost:8000/docs
echo =====================================================================
echo  Presione cualquier tecla para cerrar esta ventana auxiliar.
pause > nul
