from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class Certainty(str, Enum):
    CONFIRMED = "confirmed"
    POTENTIAL = "potential"
    HEURISTIC = "heuristic"

class Category(str, Enum):
    ERROR = "error"
    BAD_PRACTICE = "bad_practice"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"
    READABILITY = "readability"

class Finding(BaseModel):
    id: str
    category: Category
    severity: Severity
    certainty: Certainty
    file: str
    line: Optional[int] = None
    column: Optional[int] = None
    rule: str
    title: str
    description: str
    consequence: str
    recommendation: str
    source: str
    original_code: Optional[str] = None
    suggested_code: Optional[str] = None

class AIClassification(str, Enum):
    LOW = "Indicios bajos"
    MODERATE = "Indicios moderados"
    HIGH = "Indicios altos"
    INSUFFICIENT_EVIDENCE = "Evidencia insuficiente"
    UNAVAILABLE = "Análisis no disponible"

class AIAssessment(BaseModel):
    classification: AIClassification
    heuristic_score: float = Field(..., ge=0.0, le=100.0, description="Indicador heurístico no calibrado (0-100)")
    triggered_rules: List[Dict[str, Any]] = Field(default_factory=list)
    ai_reasoning: Optional[str] = None
    alternative_explanations: Optional[str] = None
    limitations: str = "El análisis de procedencia del código es orientativo. No constituye una prueba definitiva de que un programa haya sido generado por inteligencia artificial. Existe la posibilidad de falsos positivos y falsos negativos."
    human_review_recommendation: Optional[str] = None
    provider_used: Optional[str] = None

class QualityMetric(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)
    formula_explanation: str
    is_partial: bool = False
    total_files: int
    total_lines: int
    confirmed_errors: int
    potential_errors: int
    bad_practices: int
    security_risks: int
    language_distribution: Dict[str, int]
    severity_distribution: Dict[str, int]

class AuditReport(BaseModel):
    project_name: str
    timestamp: str
    processing_time_seconds: float
    files_analyzed: List[str]
    findings: List[Finding]
    ai_assessment: AIAssessment
    quality_metric: QualityMetric
    tools_used: List[str]
