import React from 'react';
import { Bot, AlertTriangle, ShieldCheck, CheckCircle2, Info } from 'lucide-react';
import { AIAssessment } from '../types';

interface AIDetectorViewProps {
  assessment: AIAssessment | null;
}

export const AIDetectorView: React.FC<AIDetectorViewProps> = ({ assessment }) => {
  if (!assessment) {
    return (
      <div className="bg-white rounded-xl p-12 text-center border border-slate-200 shadow-sm max-w-xl mx-auto my-12">
        <Bot className="w-12 h-12 text-purple-600 mx-auto mb-3" />
        <h3 className="font-bold text-slate-800 text-base mb-1">Módulo de Indicios de IA</h3>
        <p className="text-xs text-slate-500">
          Ejecuta una auditoría de código para desplegar la evaluación heurística y el diagnóstico estructurado de procedencia.
        </p>
      </div>
    );
  }

  const getClassificationBadge = (cls: string) => {
    if (cls.includes('altos')) return 'bg-purple-100 text-purple-900 border-purple-300';
    if (cls.includes('moderados')) return 'bg-amber-100 text-amber-900 border-amber-300';
    if (cls.includes('bajos')) return 'bg-emerald-100 text-emerald-900 border-emerald-300';
    return 'bg-slate-100 text-slate-800 border-slate-300';
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* Obligatory Methodological Alert Banner */}
      <div className="p-4 bg-amber-50 border-l-4 border-amber-500 text-amber-950 rounded-r-xl shadow-sm text-xs leading-relaxed flex items-start space-x-3">
        <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold uppercase tracking-wider block text-[11px] text-amber-800 mb-0.5">
            Advertencia Metodológica Obligatoria
          </span>
          <p>{assessment.limitations}</p>
        </div>
      </div>

      {/* Main Assessment Card */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-6">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center border-b border-slate-100 pb-4 gap-2">
          <div>
            <span className="text-xs font-semibold uppercase text-slate-400 tracking-wider">Clasificación de Procedencia</span>
            <div className="flex items-center space-x-3 mt-1">
              <span className={`px-3 py-1 rounded-full text-sm font-bold border ${getClassificationBadge(assessment.classification)}`}>
                {assessment.classification}
              </span>
              <span className="text-xs text-slate-500 font-mono">
                Motor: {assessment.provider_used || 'Heurísticas Locales'}
              </span>
            </div>
          </div>

          <div className="text-right">
            <span className="text-xs font-semibold uppercase text-slate-400 tracking-wider">Score Heurístico (No Calibrado)</span>
            <div className="text-2xl font-black text-slate-800 mt-1">
              {assessment.heuristic_score} <span className="text-xs text-slate-400 font-normal">/ 100</span>
            </div>
          </div>
        </div>

        {/* Triggered Rules Breakdown */}
        <div>
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700 mb-3">
            Reglas Heurísticas Transparentes Activadas:
          </h4>
          <div className="space-y-2">
            {assessment.triggered_rules.map((rule, idx) => (
              <div key={idx} className="flex justify-between items-center p-3 bg-slate-50 rounded-lg border border-slate-200 text-xs">
                <div>
                  <span className="font-mono font-bold text-slate-800 mr-2">[{rule.rule}]</span>
                  <span className="text-slate-600">{rule.description}</span>
                </div>
                {rule.weight !== 0 && (
                  <span className={`font-mono font-bold px-2 py-0.5 rounded text-[11px] ${
                    rule.weight > 0 ? 'bg-purple-100 text-purple-800' : 'bg-emerald-100 text-emerald-800'
                  }`}>
                    {rule.weight > 0 ? `+${rule.weight}` : rule.weight} pts
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* AI LLM Reasoning if available */}
        {assessment.ai_reasoning && (
          <div className="bg-purple-50/60 border border-purple-200 rounded-lg p-4">
            <div className="flex items-center space-x-2 text-purple-900 font-bold text-xs uppercase mb-1">
              <Bot className="w-4 h-4 text-purple-700" />
              <span>Razonamiento Técnico de Gemini:</span>
            </div>
            <p className="text-xs text-purple-950 leading-relaxed">{assessment.ai_reasoning}</p>
          </div>
        )}

        {/* Alternative Explanations */}
        <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
          <span className="text-[11px] font-bold uppercase text-slate-700 block mb-1">
            Explicaciones Alternativas Posibles:
          </span>
          <p className="text-xs text-slate-600 leading-relaxed">
            {assessment.alternative_explanations || 'Estructura habitual en desarrolladores que siguen guías estrictas de estilo.'}
          </p>
        </div>

        {/* Human Review Recommendation */}
        <div className="bg-emerald-50/50 border border-emerald-200 rounded-lg p-4">
          <div className="flex items-center space-x-2 text-emerald-900 font-bold text-xs uppercase mb-1">
            <ShieldCheck className="w-4 h-4 text-emerald-700" />
            <span>Recomendación de Verificación Humana:</span>
          </div>
          <p className="text-xs text-emerald-950 leading-relaxed">
            {assessment.human_review_recommendation || 'Consultar al estudiante sobre decisiones técnicas de implementación o revisar commits en Git.'}
          </p>
        </div>
      </div>
    </div>
  );
};
