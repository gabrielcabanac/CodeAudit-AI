export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type Certainty = 'confirmed' | 'potential' | 'heuristic';
export type Category = 'error' | 'bad_practice' | 'security' | 'maintainability' | 'readability';

export interface Finding {
  id: string;
  category: Category;
  severity: Severity;
  certainty: Certainty;
  file: string;
  line: number | null;
  column: number | null;
  rule: string;
  title: string;
  description: string;
  consequence: string;
  recommendation: string;
  source: string;
  original_code?: string | null;
  suggested_code?: string | null;
}

export type AIClassification = 
  | 'Indicios bajos'
  | 'Indicios moderados'
  | 'Indicios altos'
  | 'Evidencia insuficiente'
  | 'Análisis no disponible';

export interface AIAssessment {
  classification: AIClassification;
  heuristic_score: number;
  triggered_rules: Array<{ rule: string; weight: number; description: string }>;
  ai_reasoning?: string | null;
  alternative_explanations?: string | null;
  limitations: string;
  human_review_recommendation?: string | null;
  provider_used?: string | null;
}

export interface QualityMetric {
  score: number;
  formula_explanation: string;
  is_partial: boolean;
  total_files: number;
  total_lines: number;
  confirmed_errors: number;
  potential_errors: number;
  bad_practices: number;
  security_risks: number;
  language_distribution: Record<string, number>;
  severity_distribution: Record<string, number>;
}

export interface AuditReport {
  project_name: string;
  timestamp: string;
  processing_time_seconds: number;
  files_analyzed: string[];
  findings: Finding[];
  ai_assessment: AIAssessment;
  quality_metric: QualityMetric;
  tools_used: string[];
}

export interface SystemHealth {
  status: string;
  project: string;
  version: string;
  analyzers: {
    python_ast: boolean;
    ruff: boolean;
    quality_rules: boolean;
    ai_heuristics: boolean;
  };
  ai_provider: {
    configured: boolean;
    model: string;
  };
}

export interface DemoCase {
  id: string;
  title: string;
  description: string;
  language: string;
  expected_outcome: string;
  code: string;
}
