# INFORME DE ASEGURAMIENTO DE CALIDAD (QA REPORT)

**Proyecto:** CodeAudit AI  
**Responsable:** QA Lead / Equipo de Auditoría  
**Fecha:** 27 de Noviembre de 2026  
**Resultado Global:** **100% de Pruebas Aprobadas (10/10 Unitarias + Validación E2E)**

---

## 1. Matriz de Pruebas Unitarias Ejecutadas

| ID | Caso de Prueba | Entrada | Resultado Esperado | Resultado Obtenido | Estado |
|---|---|---|---|---|---|
| **UT-01** | Error de Sintaxis AST | `def test(: pass` | Detección `E999`, severidad Crítica | `E999` confirmado en línea 1 | **APROBADO** |
| **UT-02** | Variable no Definida | Uso de símbolo no asignado | Detección `F821` (`NameError`) | `F821` en línea 2 detectado | **APROBADO** |
| **UT-03** | División por Cero | `x = 100 / 0` | Detección `ZERO_DIV` | `ZERO_DIV` severidad Alta | **APROBADO** |
| **UT-04** | Integración Ruff | Imports no utilizados | Detección de regla `F401` | Reglas `F401` / `F841` reportadas | **APROBADO** |
| **UT-05** | Credenciales Expuestas | `AWS_SECRET_KEY = "..."` | Detección `SEC-001` con enmascaramiento | Detectado y enmascarado con `***` | **APROBADO** |
| **UT-06** | Llamada Insegura `eval` | `eval(user_input)` | Detección `SEC-002` severidad Alta | Regla `SEC-002` generada | **APROBADO** |
| **UT-07** | Inyección SQL | Concatenación directa en `SELECT` | Detección `SEC-003` | Regla `SEC-003` generada | **APROBADO** |
| **UT-08** | Heurística IA (Código LLM) | Docstrings + Step comments + Hints | Score heurístico $> 0$ y reglas activadas | Score 65/100, Indicios altos | **APROBADO** |
| **UT-09** | Heurística IA (Código Humano) | `# TODO: fix this hack` | Reducción de score por informalidad | Regla `HUMAN_INFORMAL_MARKERS` | **APROBADO** |
| **UT-10** | Fórmula Índice de Calidad | Código limpio vs. Código con bugs | Código limpio $> 90$, defectuoso menor | 100.0 limpio vs. 62.5 defectuoso | **APROBADO** |

---

## 2. Pruebas de Seguridad y Resiliencia
- **Ataques Zip Slip:** Se comprobó que el deserializador ZIP normaliza las rutas y descarta cualquier archivo con `../` o rutas absolutas.
- **Código no Confiable:** Ningún fragmento de código cargado es importado o ejecutado por el intérprete.
- **Inyección de Prompts:** Las llamadas a Gemini aíslan el código dentro de bloques de texto y contienen directivas explícitas para procesarlo únicamente como datos.
- **Compilación Frontend:** Bundle verificado con Vite y TypeScript sin errores.
