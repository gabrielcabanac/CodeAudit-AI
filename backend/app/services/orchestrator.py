import time
from typing import List, Dict, Any, Tuple
from app.models.schemas import Finding, AuditReport, QualityMetric, AIAssessment, Category, Severity, Certainty
from app.analyzers.python_ast import PythonASTAnalyzer
from app.analyzers.ruff_runner import RuffAnalyzer
from app.rules.quality_rules import CodeQualityRulesEngine
from app.analyzers.ai_detector import AIHeuristicsEngine
from datetime import datetime

class AnalysisOrchestrator:
    def __init__(self):
        self.ast_analyzer = PythonASTAnalyzer()
        self.ruff_analyzer = RuffAnalyzer()
        self.quality_engine = CodeQualityRulesEngine()
        self.ai_engine = AIHeuristicsEngine()

    def analyze_single_snippet(self, code: str, language: str = "python", filename: str = "snippet.py") -> AuditReport:
        start_time = time.time()
        findings: List[Finding] = []
        tools_used: List[str] = []

        # 1. Análisis de Python
        if language.lower() in ["python", "py"]:
            # AST Nativo
            ast_findings = self.ast_analyzer.analyze(code, filename)
            findings.extend(ast_findings)
            tools_used.append("Python AST")

            # Ruff
            if self.ruff_analyzer.available:
                ruff_findings = self.ruff_analyzer.analyze(code, filename)
                findings.extend(ruff_findings)
                tools_used.append("Ruff")

            # Reglas Propias
            quality_findings = self.quality_engine.analyze_python(code, filename)
            findings.extend(quality_findings)
            tools_used.append("CodeAudit Rules")
        else:
            # JS / TS / Genérico
            quality_findings = self.quality_engine.analyze_generic(code, filename, language)
            findings.extend(quality_findings)
            tools_used.append(f"CodeAudit {language.upper()} Engine")

        # Deduplicar hallazgos que coincidan en (archivo, línea, categoría de error parecida)
        unique_findings = self._deduplicate_findings(findings)

        # 2. Evaluación de Indicios de IA
        ai_assessment = self.ai_engine.assess(code, language)
        tools_used.append(ai_assessment.provider_used or "Local Heuristics")

        # 3. Métricas y Calidad
        lines = code.splitlines()
        total_lines = len(lines)
        total_files = 1
        quality_metric = self._calculate_quality_metric(unique_findings, total_files, total_lines, {language: total_lines})

        processing_time = round(time.time() - start_time, 3)

        return AuditReport(
            project_name="Análisis de Código",
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            processing_time_seconds=processing_time,
            files_analyzed=[filename],
            findings=unique_findings,
            ai_assessment=ai_assessment,
            quality_metric=quality_metric,
            tools_used=list(set(tools_used))
        )

    def analyze_multi_files(self, file_contents: List[Tuple[str, str, str]], project_name: str = "Proyecto Multi-archivo") -> AuditReport:
        """
        file_contents: Lista de tuplas (filename, content, language)
        """
        start_time = time.time()
        all_findings: List[Finding] = []
        tools_used: List[str] = []
        files_analyzed: List[str] = []
        language_dist: Dict[str, int] = {}
        total_lines = 0
        aggregated_code_for_ai = []

        for fname, content, lang in file_contents:
            files_analyzed.append(fname)
            lines_cnt = len(content.splitlines())
            total_lines += lines_cnt
            language_dist[lang] = language_dist.get(lang, 0) + lines_cnt

            if lang.lower() in ["python", "py"]:
                all_findings.extend(self.ast_analyzer.analyze(content, fname))
                tools_used.append("Python AST")
                if self.ruff_analyzer.available:
                    all_findings.extend(self.ruff_analyzer.analyze(content, fname))
                    tools_used.append("Ruff")
                all_findings.extend(self.quality_engine.analyze_python(content, fname))
                tools_used.append("CodeAudit Rules")
            else:
                all_findings.extend(self.quality_engine.analyze_generic(content, fname, lang))
                tools_used.append(f"CodeAudit {lang.upper()} Engine")

            if len(aggregated_code_for_ai) < 3:
                aggregated_code_for_ai.append(content[:1500])

        unique_findings = self._deduplicate_findings(all_findings)
        
        # Evaluar indicios de IA sobre una muestra representativa
        sample_code = "\n# --- SIGUIENTE ARCHIVO ---\n".join(aggregated_code_for_ai)
        ai_assessment = self.ai_engine.assess(sample_code, "mixed")
        tools_used.append(ai_assessment.provider_used or "Local Heuristics")

        quality_metric = self._calculate_quality_metric(unique_findings, len(files_analyzed), total_lines, language_dist)
        processing_time = round(time.time() - start_time, 3)

        return AuditReport(
            project_name=project_name,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            processing_time_seconds=processing_time,
            files_analyzed=files_analyzed,
            findings=unique_findings,
            ai_assessment=ai_assessment,
            quality_metric=quality_metric,
            tools_used=list(set(tools_used))
        )

    def _deduplicate_findings(self, findings: List[Finding]) -> List[Finding]:
        seen = set()
        deduped = []
        for f in findings:
            # Key basada en archivo, línea y título
            key = (f.file, f.line, f.rule)
            if key not in seen:
                seen.add(key)
                deduped.append(f)
        return deduped

    def _calculate_quality_metric(self, findings: List[Finding], total_files: int, total_lines: int, lang_dist: Dict[str, int]) -> QualityMetric:
        """
        Fórmula documentada del Índice de Calidad (0 - 100):
        Calidad Base = 100.
        Penalización por Densidad Ponderada:
        Cada error crítico/alto: -15 pts
        Cada riesgo de seguridad: -12 pts
        Cada error medio / mala práctica media: -5 pts
        Cada hallazgo menor/info: -2 pts
        Normalizado por volumen: Para evitar castigar proyectos grandes,
        se calcula el Factor de Defectos por 100 Líneas (Defect Density).
        """
        confirmed_errors = 0
        potential_errors = 0
        bad_practices = 0
        security_risks = 0
        severity_dist = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}

        penalty_points = 0.0

        for f in findings:
            severity_dist[f.severity.value] = severity_dist.get(f.severity.value, 0) + 1
            if f.category == Category.ERROR:
                if f.certainty == Certainty.CONFIRMED:
                    confirmed_errors += 1
                    penalty_points += 15.0 if f.severity in [Severity.CRITICAL, Severity.HIGH] else 8.0
                else:
                    potential_errors += 1
                    penalty_points += 5.0
            elif f.category == Category.SECURITY:
                security_risks += 1
                penalty_points += 12.0
            else:
                bad_practices += 1
                penalty_points += 4.0 if f.severity == Severity.MEDIUM else 2.0

        if total_lines == 0:
            score = 100.0
        else:
            # Atenuar penalización en bases de código grandes con logaritmo
            effective_lines = max(50, total_lines)
            density_factor = (penalty_points / (effective_lines / 50))
            score = max(0.0, min(100.0, 100.0 - density_factor))

        formula_text = (
            "Índice = max(0, 100 - (Puntos_Penalización / (Líneas / 50))). "
            "Pesos: Errores confirmados (15 pts), Seguridad (12 pts), Malas prácticas (2-4 pts). "
            "No penaliza por indicios de IA."
        )

        return QualityMetric(
            score=round(score, 1),
            formula_explanation=formula_text,
            is_partial=False,
            total_files=total_files,
            total_lines=total_lines,
            confirmed_errors=confirmed_errors,
            potential_errors=potential_errors,
            bad_practices=bad_practices,
            security_risks=security_risks,
            language_distribution=lang_dist,
            severity_distribution=severity_dist
        )
