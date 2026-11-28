# ARQUITECTURA DEL SISTEMA — CODEAUDIT AI

## 1. Visión General
CodeAudit AI ha sido diseñado bajo una arquitectura modular por capas desacopladas, asegurando alta cohesión, bajo acoplamiento y estricta seguridad en el procesamiento de código no confiable.

```mermaid
graph TD
    User([Usuario / Evaluador]) -->|Navegador| UI[Frontend React + Monaco + Tailwind]
    UI -->|HTTP / JSON| API[FastAPI Gateway REST]
    
    subgraph Backend Core
        API --> Orchestrator[Analysis Orchestrator]
        Orchestrator --> AST[Python AST Analyzer]
        Orchestrator --> Ruff[Ruff Linter Runner]
        Orchestrator --> Rules[Code Quality & Security Rules]
        Orchestrator --> AIH[AI Heuristics Engine]
        
        AIH -.->|Desacoplado| Gemini[Gemini AI Provider]
    end
    
    Orchestrator --> MetricCalc[Quality Score & Deduplicator]
    MetricCalc --> ReportGenerator[Audit Report Model]
    ReportGenerator --> UI
    UI --> PDF[jsPDF Report Generator]
```

## 2. Componentes Principales

### 2.1 Frontend (React + Vite + TypeScript)
- **Editor Monaco:** Proporciona resaltado de sintaxis profesional, numeración de líneas y edición sin alterar el entorno local.
- **Dashboard de Métricas:** KPIs en tiempo real de índice de calidad (0-100), errores confirmados, indicios de IA y gráficos con Recharts.
- **Visor de Hallazgos:** Vista dividida (tabla interactiva + panel de inspección) con visualización de línea afectada, consecuencia técnica y recomendación con botón de copiado.
- **Generador de Reportes PDF:** Implementado con `jsPDF` y `jspdf-autotable` para emitir reportes formales listos para auditoría sin requerir servicios externos.

### 2.2 Backend (FastAPI + Pydantic)
- **Endpoints REST:**
  - `GET /api/health`: Monitor de salud del backend, Ruff y proveedor LLM.
  - `GET /api/capabilities`: Capacidades y lenguajes soportados.
  - `GET /api/demo-cases`: Casos del laboratorio académico.
  - `POST /api/analyze/code`, `POST /api/analyze/files`, `POST /api/analyze/project`: Procesamiento de código, múltiples archivos y proyectos ZIP.
- **Seguridad en Extracción:** Verificación estricta de rutas relativas para neutralizar ataques de tipo *Zip Slip* y descarte de archivos sensibles o binarios.

### 2.3 Motores de Análisis
- **Python AST:** Construye el árbol sintáctico sin ejecutar el código, detectando `SyntaxError`, `NameError` y divisiones por cero (`ZeroDivisionError`).
- **Ruff Runner:** Ejecuta el linter en un subproceso seguro sin `shell=True` sobre archivos temporales aislados.
- **Motor Propio de Reglas:** Evalúa complejidad ciclomática de McCabe, profundidad de anidamiento, código duplicado (DRY) y riesgos de inyección SQL, `eval()` y contraseñas expuestas.
- **Motor Híbrido de IA:** Evalúa patrones estilísticos (densidad de docstrings, tipos perfectos, comentarios paso a paso) y, si se configura `GEMINI_API_KEY`, consulta al modelo estructurado tratando el código como datos no confiables para evitar inyecciones de prompt.
