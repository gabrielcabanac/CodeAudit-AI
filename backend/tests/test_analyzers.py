import pytest
from app.analyzers.python_ast import PythonASTAnalyzer
from app.analyzers.ruff_runner import RuffAnalyzer
from app.rules.quality_rules import CodeQualityRulesEngine
from app.analyzers.ai_detector import AIHeuristicsEngine
from app.services.orchestrator import AnalysisOrchestrator
from app.models.schemas import Category, Severity, Certainty

def test_ast_syntax_error():
    analyzer = PythonASTAnalyzer()
    code = "def test_syntax(: pass"
    findings = analyzer.analyze(code, "test.py")
    assert len(findings) > 0
    assert findings[0].rule == "E999"
    assert findings[0].category == Category.ERROR
    assert findings[0].severity == Severity.CRITICAL

def test_ast_undefined_variable():
    analyzer = PythonASTAnalyzer()
    code = """def calc():
    return a + 10
"""
    findings = analyzer.analyze(code, "test.py")
    undef = [f for f in findings if f.rule == "F821"]
    assert len(undef) > 0
    assert undef[0].line == 2
    assert "no ha sido declarada" in undef[0].description

def test_ast_zero_division():
    analyzer = PythonASTAnalyzer()
    code = "x = 100 / 0"
    findings = analyzer.analyze(code, "test.py")
    zero_div = [f for f in findings if f.rule == "ZERO_DIV"]
    assert len(zero_div) > 0
    assert zero_div[0].severity == Severity.HIGH

def test_ruff_runner():
    analyzer = RuffAnalyzer()
    if not analyzer.available:
        pytest.skip("Ruff no está disponible en este entorno")
    code = """import os
import math

def foo():
    x = 1
    return 2
"""
    findings = analyzer.analyze(code, "test.py")
    rules = [f.rule for f in findings]
    # F401 (unused import) o F841 (unused variable)
    assert any(r.startswith("F4") or r.startswith("F8") for r in rules)

def test_security_rules_secrets():
    engine = CodeQualityRulesEngine()
    code = 'AWS_SECRET_KEY = "AKIA1234567890EXAMPLE"'
    findings = engine.analyze_python(code, "test.py")
    sec_findings = [f for f in findings if f.category == Category.SECURITY]
    assert len(sec_findings) > 0
    assert "AKIA" not in sec_findings[0].original_code or "*" in sec_findings[0].original_code

def test_security_rules_eval():
    engine = CodeQualityRulesEngine()
    code = "res = eval(user_input)"
    findings = engine.analyze_python(code, "test.py")
    sec_eval = [f for f in findings if f.rule == "SEC-002"]
    assert len(sec_eval) > 0
    assert sec_eval[0].severity == Severity.HIGH

def test_security_rules_sqli():
    engine = CodeQualityRulesEngine()
    code = "query = 'SELECT * FROM users WHERE name = ' + user_param"
    findings = engine.analyze_python(code, "test.py")
    sqli = [f for f in findings if f.rule == "SEC-003"]
    assert len(sqli) > 0
    assert sqli[0].category == Category.SECURITY

def test_ai_heuristics_high_ai():
    engine = AIHeuristicsEngine()
    ai_code = '''from typing import List, Dict

def compute_values(items: List[int]) -> Dict[str, float]:
    """
    Calculate summary stats.

    Parameters:
    items (List[int]): list of integers.

    Returns:
    Dict[str, float]: dictionary.
    """
    # Step 1: Calculate sum
    val_sum = sum(items)
    # Step 2: Calculate mean
    mean = val_sum / len(items)
    return {"mean": mean}
'''
    assessment = engine.assess(ai_code, "python")
    assert assessment.heuristic_score > 0
    assert len(assessment.triggered_rules) > 0
    assert "limitations" in assessment.model_dump()

def test_ai_heuristics_human_informal():
    engine = AIHeuristicsEngine()
    human_code = '''# TODO: fix this hack later
# ojo temporal
def test_func():
    a = 1
    # FIXME: verificar rendimiento
    return a
'''
    assessment = engine.assess(human_code, "python")
    rules = [r["rule"] for r in assessment.triggered_rules]
    assert "HUMAN_INFORMAL_MARKERS" in rules

def test_quality_score_formula():
    orchestrator = AnalysisOrchestrator()
    clean_code = """def saludar(nombre: str) -> str:
    return f"Hola {nombre}"
"""
    clean_report = orchestrator.analyze_single_snippet(clean_code, "python")
    assert clean_report.quality_metric.score >= 90.0

    buggy_code = """def error_func():
    x = 10 / 0
    y = z + 1
    eval("print('hi')")
"""
    buggy_report = orchestrator.analyze_single_snippet(buggy_code, "python")
    assert buggy_report.quality_metric.score < clean_report.quality_metric.score
