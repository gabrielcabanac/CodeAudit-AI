# GUION DE EXPOSICIÓN — DEMOSTRACIÓN EN VIVO (5 MINUTOS)

**Curso:** SI806U — Desarrollo Adaptativo e Integración de Software  
**Profesor:** Carlos Janjachi Toribio  
**Estudiante:** Gabriel Cabana  
**Duración Total:** 5 Minutos  

---

## Estructura de la Presentación

### Minuto 0:00 - 0:45 | Introducción y Planteamiento del Problema
> *"Buenos días, profesor Carlos Janjachi. Hoy presento **CodeAudit AI**, una plataforma de auditoría inteligente de código fuente diseñada para resolver los tres requerimientos fundamentales del laboratorio: identificar indicios de código generado por IA, detectar errores sintácticos y lógicos reales, y auditar malas prácticas y seguridad en el software.*
> 
> *A diferencia de herramientas superficiales, CodeAudit AI funciona 100% de manera local, sin necesidad de conexión externa para sus motores de análisis estático basados en AST y Ruff."*

### Minuto 0:45 - 1:30 | Arquitectura del Sistema
> *(Mostrar la vista de Metodología y el estado de los analizadores en la barra lateral).*  
> *"La arquitectura separa limpiamente el Frontend en React y TypeScript del Backend en FastAPI. Implementamos un motor de análisis estático con el AST de Python para detectar errores gramaticales y resolución de variables, el linter de alto rendimiento Ruff para cumplimiento de estándares PEP, un motor propio de reglas para complejidad ciclomática y seguridad, y un evaluador heurístico para indicios de IA enriquecido opcionalmente con Google Gemini."*

### Minuto 1:30 - 2:30 | Demostración 1: Detección de Errores y Malas Prácticas
> *(Ir a 'Laboratorio de Pruebas' -> Ejecutar 'Caso 3: Código con Errores Reales').*  
> *"Al presionar ejecutar, observamos el análisis inmediato en el Dashboard: detecta con certeza confirmada la variable no definida `subtotal` que causaría un `NameError` en tiempo de ejecución, así como una división directa por cero. Si vamos al Visor de Hallazgos, cada incidencia nos muestra la línea afectada, la consecuencia técnica y la recomendación exacta con opción de copiado."*

### Minuto 2:30 - 3:30 | Demostración 2: Indicios de IA vs. Autoría Humana
> *(Ir a 'Laboratorio de Pruebas' -> Ejecutar 'Caso 2: Código con Indicios de IA' y luego 'Caso 1: Humano').*  
> *"En el módulo de IA, nuestro sistema no emite una 'probabilidad falsa', sino una clasificación transparente basada en evidencias verificables: en el código generado por IA identifica comentarios paso a paso ('Step 1, Step 2'), densidad de docstrings canónicos y tipado estricto.  
> Por el contrario, en el caso humano, la presencia de marcadores informales como `# TODO` o comentarios de depuración reduce el score, mostrando una advertencia metodológica obligatoria que recuerda que el análisis es orientativo y no penaliza la calidad técnica del software."*

### Minuto 3:30 - 4:15 | Demostración 3: Auditoría de Seguridad y Exportación PDF
> *(Ejecutar 'Caso 5: Seguridad' y hacer clic en 'Exportar Informe PDF').*  
> *"En seguridad, el sistema detecta credenciales incrustadas enmascarándolas automáticamente para proteger los secretos, llamadas peligrosas a `eval()` y consultas SQL concatenadas vulnerables a inyección. Finalmente, generamos con un solo clic el informe oficial en PDF, que consolida el resumen ejecutivo, métricas de calidad y la tabla de hallazgos para presentar a gerencia o al equipo de desarrollo."*

### Minuto 4:15 - 5:00 | Conclusiones y Preguntas
> *"En conclusión, CodeAudit AI demuestra que la combinación de análisis estático riguroso y heurísticas transparentes permite auditar software de forma rápida, segura y comprensible tanto para estudiantes como para desarrolladores senior. Quedo atento a sus preguntas."*

---

## Banco de Preguntas y Respuestas Rápidas para el Profesor

**P1: ¿Por qué no basar la detección de IA puramente en un modelo LLM?**  
*R:* Porque los modelos LLM pueden alucinar, tienen costo de API y fallan si no hay conexión a internet. CodeAudit AI utiliza un sistema híbrido: reglas heurísticas locales deterministas que funcionan siempre sin internet, y el modelo LLM como enriquecedor secundario cuando está disponible.

**P2: ¿Cómo evitan que un atacante ejecute código malicioso al subirlo para auditoría?**  
*R:* El código fuente nunca es importado ni ejecutado por el intérprete de Python. Se procesa estrictamente como una estructura de datos abstracta mediante `ast.parse()`, garantizando aislamiento absoluto.

**P3: ¿Cómo calcula el sistema el Índice de Calidad?**  
*R:* Emplea una fórmula documentada basada en densidad de defectos normalizada por cada 50 líneas efectivas de código. Penaliza con mayor peso los errores sintácticos confirmados y las vulnerabilidades de seguridad, asegurando que un proyecto grande con más líneas no obtenga una mala calificación artificialmente.
