import re
from typing import List, Dict, Any, Optional
from app.models.schemas import AIAssessment, AIClassification
from app.providers.gemini_provider import GeminiAIProvider

class AIHeuristicsEngine:
    """
    Motor híbrido de evaluación de indicios de IA.
    Aplica análisis de características léxicas/estructurales y lo combina con el proveedor LLM si está disponible.
    """
    def __init__(self):
        self.gemini_provider = GeminiAIProvider()

    def assess(self, code: str, language: str = "python") -> AIAssessment:
        lines = code.splitlines()
        total_lines = len([l for l in lines if l.strip()])
        
        # Si el código es muy corto, no hay evidencia suficiente
        if total_lines < 4:
            return AIAssessment(
                classification=AIClassification.INSUFFICIENT_EVIDENCE,
                heuristic_score=10.0,
                triggered_rules=[{"rule": "SHORT_CODE", "weight": 0, "description": "Fragmento demasiado corto para evaluar procedencia."}],
                ai_reasoning=None,
                alternative_explanations="Código muy reducido para identificar patrones estadísticos o de estilo.",
                human_review_recommendation="Solicitar un fragmento más representativo del proyecto."
            )

        # 1. Reglas Heurísticas Transparentes
        score = 0.0
        rules_triggered = []

        # Heurística 1: Estilo de comentarios ultra-explicativos ("Here we...", "This function does...")
        ai_comment_patterns = [
            (r'#\s*(Initialize|Define|Function to|Helper function|Calculate|Check if|Set up|Step \d+:)', "Patrón de comentarios en inglés explicativo paso a paso"),
            (r'#\s*(Aquí inicializamos|Función que se encarga de|Paso \d+:|Esta función calcula)', "Comentarios explicativos paso a paso en español"),
        ]

        docstring_count = len(re.findall(r'"""[\s\S]*?"""', code))
        if docstring_count >= 1:
            score += 15.0
            rules_triggered.append({
                "rule": "HIGH_DOCSTRING_DENSITY",
                "weight": 15.0,
                "description": f"Presencia consistente de docstrings estructurados ({docstring_count} bloques)."
            })

        # Heurística 2: Presencia de anotaciones de tipo (Type Hints)
        type_hint_matches = len(re.findall(r'def\s+\w+\s*\(.*:\s*\w+.*\)', code))
        if type_hint_matches >= 1:
            score += 20.0
            rules_triggered.append({
                "rule": "EXHAUSTIVE_TYPE_HINTS",
                "weight": 20.0,
                "description": "Anotación exhaustiva y precisa de tipos en firmas de funciones."
            })

        # Heurística 3: Comentarios de marcadores de tutorial o IA
        marker_count = 0
        for pattern, desc in ai_comment_patterns:
            matches = len(re.findall(pattern, code, re.IGNORECASE))
            if matches > 0:
                marker_count += matches
        if marker_count >= 1:
            score += 20.0
            rules_triggered.append({
                "rule": "STEP_BY_STEP_COMMENTS",
                "weight": 20.0,
                "description": f"Patrón de comentarios instruccionales paso a paso ({marker_count} ocurrencias)."
            })

        # Heurística 4: Comentarios humanos informales (reducen indicio de IA)
        informal_count = len(re.findall(r'#\s*(TODO|FIXME|hack|ojo|temporal|revisar|test)', code, re.IGNORECASE))
        if informal_count > 0:
            score = max(0.0, score - 20.0)
            rules_triggered.append({
                "rule": "HUMAN_INFORMAL_MARKERS",
                "weight": -20.0,
                "description": f"Presencia de comentarios informales de desarrollo humano ({informal_count} ocurrencias)."
            })

        # Heurística 5: Uniformidad de identación estricta y nombres 'textbook'
        textbook_names = len(re.findall(r'\b(result|data|temp|item|value|response|is_valid|helper)\b', code))
        if textbook_names >= 4:
            score += 10.0
            rules_triggered.append({
                "rule": "TEXTBOOK_IDENTIFIERS",
                "weight": 10.0,
                "description": "Uso intensivo de identificadores canónicos de libros de texto / respuestas LLM."
            })

        score = min(100.0, max(0.0, score))

        # Clasificación base por heurística
        if score >= 60.0:
            classification = AIClassification.HIGH
        elif score >= 35.0:
            classification = AIClassification.MODERATE
        else:
            classification = AIClassification.LOW

        ai_reasoning = None
        alternative_explanations = "El código podría haber sido escrito por un desarrollador experimentado que aplica estándares estrictos de documentación (PEP 257) y tipado (PEP 484)."
        human_review = "Verificar historial de commits en Git o consultar al estudiante sobre el diseño de la solución."
        provider_used = "Heurísticas Locales (Sin API)"

        # 2. Si el proveedor de Gemini está activo, enriquecer con análisis de IA
        if self.gemini_provider.is_available():
            llm_eval = self.gemini_provider.evaluate_ai_indicators(code, language)
            if llm_eval:
                provider_used = f"Google Gemini ({self.gemini_provider.model_name})"
                if "classification" in llm_eval:
                    raw_cls = llm_eval["classification"]
                    for enum_val in AIClassification:
                        if enum_val.value.lower() in raw_cls.lower():
                            classification = enum_val
                            break
                ai_reasoning = llm_eval.get("reasoning")
                if llm_eval.get("alternative_explanations"):
                    alternative_explanations = llm_eval.get("alternative_explanations")
                if llm_eval.get("human_review_recommendation"):
                    human_review = llm_eval.get("human_review_recommendation")
                if llm_eval.get("indicators_observed"):
                    for ind in llm_eval["indicators_observed"]:
                        rules_triggered.append({
                            "rule": "GEMINI_OBSERVATION",
                            "weight": 0.0,
                            "description": f"Observación de IA: {ind}"
                        })

        return AIAssessment(
            classification=classification,
            heuristic_score=round(score, 1),
            triggered_rules=rules_triggered,
            ai_reasoning=ai_reasoning,
            alternative_explanations=alternative_explanations,
            human_review_recommendation=human_review,
            provider_used=provider_used
        )
