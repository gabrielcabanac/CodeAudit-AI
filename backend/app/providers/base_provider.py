from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

class BaseAIProvider(ABC):
    @abstractmethod
    def evaluate_ai_indicators(self, code_snippet: str, language: str) -> Optional[Dict[str, Any]]:
        """
        Envía fragmentos autorizados y solicita evaluación estructurada de indicios.
        Retorna dict con reasoning, alternative_explanations, etc. o None si falla.
        """
        pass
