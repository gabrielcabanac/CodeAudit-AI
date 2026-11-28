import React from 'react';
import { 
  CheckCircle, 
  AlertCircle, 
  AlertTriangle, 
  ShieldAlert, 
  FileCode, 
  Bot, 
  Layers, 
  Clock, 
  FileDown 
} from 'lucide-react';
import { ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';
import { AuditReport } from '../types';
import { exportAuditPDF } from '../utils/pdfGenerator';

interface DashboardViewProps {
  report: AuditReport | null;
  onNavigateToFindings: () => void;
  onNavigateToDemo: () => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({
  report,
  onNavigateToFindings,
  onNavigateToDemo
}) => {
  if (!report) {
    return (
      <div className="bg-white rounded-xl p-12 text-center border border-slate-200 shadow-sm max-w-2xl mx-auto my-12">
        <div className="w-16 h-16 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-4 text-[#1E3A5F]">
          <FileCode className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-slate-800 mb-2">Aún no se ha realizado ninguna auditoría</h2>
        <p className="text-sm text-slate-500 mb-6">
          Ingresa un fragmento de código, carga archivos fuente o prueba un caso del Laboratorio de Demostración para visualizar métricas reales.
        </p>
        <button
          onClick={onNavigateToDemo}
          className="px-5 py-2.5 bg-[#1E3A5F] text-white text-sm font-semibold rounded-lg hover:bg-slate-800 transition cursor-pointer shadow-sm"
        >
          Ir al Laboratorio de Pruebas
        </button>
      </div>
    );
  }

  const { quality_metric, ai_assessment, findings } = report;

  // Chart data
  const severityData = [
    { name: 'Crítica', value: quality_metric.severity_distribution.critical || 0, color: '#DC2626' },
    { name: 'Alta', value: quality_metric.severity_distribution.high || 0, color: '#EA580C' },
    { name: 'Media', value: quality_metric.severity_distribution.medium || 0, color: '#D97706' },
    { name: 'Baja', value: quality_metric.severity_distribution.low || 0, color: '#2563EB' },
    { name: 'Info', value: quality_metric.severity_distribution.info || 0, color: '#64748B' },
  ].filter(d => d.value > 0);

  const categoryData = [
    { name: 'Errores', count: quality_metric.confirmed_errors + quality_metric.potential_errors },
    { name: 'Malas Prácticas', count: quality_metric.bad_practices },
    { name: 'Seguridad', count: quality_metric.security_risks },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner / Actions */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
        <div>
          <div className="flex items-center space-x-2">
            <h2 className="text-xl font-bold text-slate-900">{report.project_name}</h2>
            <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded font-mono">
              {report.files_analyzed.length} archivo(s)
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Auditado el {report.timestamp} en {report.processing_time_seconds}s mediante {report.tools_used.join(', ')}
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => exportAuditPDF(report)}
            className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg text-xs font-semibold hover:bg-emerald-700 shadow-sm transition"
          >
            <FileDown className="w-4 h-4" />
            <span>Exportar Informe PDF</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Score Card */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm relative overflow-hidden">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1">Índice de Calidad</div>
          <div className="flex items-baseline space-x-2">
            <span className={`text-4xl font-extrabold ${
              quality_metric.score >= 80 ? 'text-emerald-600' : quality_metric.score >= 50 ? 'text-amber-500' : 'text-red-600'
            }`}>
              {quality_metric.score}
            </span>
            <span className="text-slate-400 text-xs font-medium">/ 100</span>
          </div>
          <p className="text-[11px] text-slate-500 mt-2">Métrica estática normalizada por líneas</p>
          <div className={`absolute top-0 right-0 w-2 h-full ${
            quality_metric.score >= 80 ? 'bg-emerald-500' : quality_metric.score >= 50 ? 'bg-amber-500' : 'bg-red-500'
          }`} />
        </div>

        {/* Confirmed Errors */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Errores Confirmados</span>
            <AlertCircle className="w-4 h-4 text-red-600" />
          </div>
          <div className="text-3xl font-extrabold text-red-600 mt-2">
            {quality_metric.confirmed_errors}
          </div>
          <p className="text-[11px] text-slate-500 mt-2">Sintaxis, tipos y variables (AST/Ruff)</p>
        </div>

        {/* Security Risks */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Riesgos de Seguridad</span>
            <ShieldAlert className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-3xl font-extrabold text-amber-600 mt-2">
            {quality_metric.security_risks}
          </div>
          <p className="text-[11px] text-slate-500 mt-2">SQLi, eval() y credenciales expuestas</p>
        </div>

        {/* AI Assessment */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Indicios de IA</span>
            <Bot className="w-4 h-4 text-purple-600" />
          </div>
          <div className="text-lg font-bold text-purple-700 mt-2">
            {ai_assessment.classification}
          </div>
          <p className="text-[11px] text-slate-500 mt-1">
            Score heurístico: {ai_assessment.heuristic_score}/100
          </p>
        </div>
      </div>

      {/* AI Assessment Inline Banner & Breakdown */}
      <div className="bg-purple-50/70 border border-purple-200 rounded-xl p-5 shadow-sm space-y-3">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 border-b border-purple-200/60 pb-3">
          <div className="flex items-center space-x-2">
            <Bot className="w-5 h-5 text-purple-700" />
            <h3 className="font-bold text-purple-950 text-sm">Evaluación de Procedencia e Indicios de IA</h3>
            <span className="text-xs px-2.5 py-0.5 rounded-full font-bold bg-purple-200 text-purple-900">
              {ai_assessment.classification}
            </span>
          </div>
          <span className="text-xs text-purple-800 font-mono">
            Score Heurístico: {ai_assessment.heuristic_score} / 100 ({ai_assessment.provider_used || 'Heurísticas Locales'})
          </span>
        </div>

        <p className="text-xs text-purple-900/80 italic">
          "{ai_assessment.limitations}"
        </p>

        {ai_assessment.triggered_rules.length > 0 && (
          <div className="flex flex-wrap gap-2 pt-1">
            {ai_assessment.triggered_rules.map((r, i) => (
              <span key={i} className="text-[11px] bg-white border border-purple-200 text-purple-900 px-2.5 py-1 rounded-md shadow-2xs">
                <strong>[{r.rule}]:</strong> {r.description}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Secondary Metrics & Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Severity Chart */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <h3 className="text-sm font-bold text-slate-800 mb-4">Distribución por Severidad</h3>
          <div className="h-56">
            {severityData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={severityData}
                    cx="50%"
                    cy="50%"
                    innerRadius={45}
                    outerRadius={75}
                    paddingAngle={4}
                    dataKey="value"
                    label={({ name, value }) => `${name}: ${value}`}
                  >
                    {severityData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-xs text-slate-400">
                Sin hallazgos registrados.
              </div>
            )}
          </div>
        </div>

        {/* Category Chart */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <h3 className="text-sm font-bold text-slate-800 mb-4">Hallazgos por Categoría</h3>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryData}>
                <XAxis dataKey="name" fontSize={11} stroke="#64748B" />
                <YAxis fontSize={11} stroke="#64748B" />
                <Tooltip />
                <Bar dataKey="count" fill="#1E3A5F" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Quick link to table */}
      <div className="bg-slate-900 text-white p-5 rounded-xl flex items-center justify-between">
        <div>
          <h4 className="font-semibold text-sm">Exploración Interactiva de Hallazgos</h4>
          <p className="text-xs text-slate-400 mt-0.5">
            Se encontraron {findings.length} incidencia(s) con línea, regla, consecuencia y solución recomendada.
          </p>
        </div>
        <button
          onClick={onNavigateToFindings}
          className="px-4 py-2 bg-[#14B8A6] text-slate-950 font-bold text-xs rounded-lg hover:bg-teal-400 transition cursor-pointer"
        >
          Ver Tabla Detallada &rarr;
        </button>
      </div>
    </div>
  );
};
