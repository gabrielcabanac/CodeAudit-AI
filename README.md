# CodeAudit AI — Sistema Inteligente de Auditoría de Código Fuente

**Curso:** SI806U — Desarrollo Adaptativo e Integración de Software  
**Institución:** Universidad Nacional de Ingeniería (UNI)  
**Profesor:** Carlos Janjachi Toribio  

---

## 1. Descripción y Objetivo General
CodeAudit AI es una plataforma empresarial y académica de auditoría estática de software. Integra de forma híbrida:
1. **Detección de Indicios de IA:** Sistema heurístico transparente y enriquecimiento desacoplado con LLM (Google Gemini).
2. **Detección de Errores Reales:** Verificación de sintaxis, variables no declaradas (`NameError`), tipos y divisiones entre cero con **Python AST** y **Ruff**.
3. **Detección de Malas Prácticas y Seguridad:** Cálculo de complejidad ciclomática, código duplicado (violaciones DRY), anidamiento excesivo y patrones de riesgo (inyección SQL, llamadas `eval`, secretos y API Keys expuestas con enmascaramiento).

Funciona **100% de forma local y sin conexión a internet**, sin costos de infraestructura y sin depender obligatoriamente de una API Key externa.

---

## 2. Stack Tecnológico

| Capa | Tecnologías |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS v4, Monaco Editor, Lucide React, Recharts, jsPDF + AutoTable |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 |
| **Motor Estático** | Python AST Nativo, Ruff Linter (subprocesos controlados sin shell) |
| **IA & Heurísticas** | Heurísticas léxico-estadísticas locales + Interfaz desacoplada `BaseAIProvider` (Google Gemini) |

---

## 3. Instalación y Ejecución Rápida

### En Windows (Recomendado)
Simplemente haz doble clic o ejecuta desde PowerShell/CMD:
```cmd
start.bat
```
El script verificará Python y Node.js e iniciará automáticamente el Backend en `http://localhost:8000` y el Frontend en `http://localhost:5173`.

### Ejecución Manual

#### 1. Backend:
```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 2. Frontend:
```bash
cd frontend
npm install
npm run dev
```

---

## 4. Endpoints de la API REST

- `GET /api/health`: Estado en tiempo real del backend, disponibilidad de Ruff y estado del proveedor de IA.
- `GET /api/capabilities`: Resumen de lenguajes y niveles de análisis soportados.
- `GET /api/demo-cases`: Casos reales preconfigurados para la demostración académica.
- `POST /api/analyze/code`: Análisis de un fragmento de código enviado desde el editor Monaco.
- `POST /api/analyze/files`: Carga y análisis multipropósito de archivos individuales.
- `POST /api/analyze/project`: Carga de archivos ZIP con sanitización de rutas (antiexplotación Zip Slip) y exclusión de directorios irrelevantes (`node_modules`, `.git`, `.venv`).

---

## 5. Pruebas Automatizadas
Para ejecutar la suite de pruebas unitarias:
```bash
cd backend
python -m pytest tests/
```
Resultado: **10/10 pruebas unitarias aprobadas**.

---

## 6. Documentación Adicional
- [docs/ARQUITECTURA.md](file:///C:/Proy%20CodeAudi/CodeAudit-AI/docs/ARQUITECTURA.md): Diagrama de componentes, flujo de análisis y decisiones arquitectónicas.
- [docs/METODOLOGIA.md](file:///C:/Proy%20CodeAudi/CodeAudit-AI/docs/METODOLOGIA.md): Explicación pedagógica de AST, linters, complejidad ciclomática y fórmula del índice de calidad.
- [docs/QA_REPORT.md](file:///C:/Proy%20CodeAudi/CodeAudit-AI/docs/QA_REPORT.md): Matriz de pruebas de QA, casos ejecutados y evidencias.
- [docs/GUIA_DEMO.md](file:///C:/Proy%20CodeAudi/CodeAudit-AI/docs/GUIA_DEMO.md): Guion de exposición en vivo de 5 minutos y banco de preguntas/respuestas para el profesor.
