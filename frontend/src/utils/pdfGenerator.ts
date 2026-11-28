import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';
import type { AuditReport } from '../types';

export function exportAuditPDF(report: AuditReport) {
  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4'
  });

  const primaryColor = [15, 23, 42]; // #0F172A

  // 1. Portada y Cabecera Corporativa
  doc.setFillColor(primaryColor[0], primaryColor[1], primaryColor[2]);
  doc.rect(0, 0, 210, 45, 'F');

  doc.setTextColor(255, 255, 255);
  doc.setFontSize(22);
  doc.setFont('helvetica', 'bold');
  doc.text('CodeAudit AI — Informe de Auditoría', 14, 22);

  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.text('Plataforma Inteligente de Auditoría Estática de Software', 14, 30);
  doc.text(`Fecha: ${report.timestamp} | Tiempo: ${report.processing_time_seconds}s`, 14, 37);

  // 2. Resumen Ejecutivo y Métricas
  doc.setTextColor(15, 23, 42);
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('1. Resumen Ejecutivo', 14, 55);

  const summaryData = [
    ['Índice de Calidad del Código', `${report.quality_metric.score} / 100`],
    ['Archivos Analizados', `${report.quality_metric.total_files} (${report.files_analyzed.join(', ')})`],
    ['Líneas de Código (LOC)', `${report.quality_metric.total_lines}`],
    ['Errores Confirmados (Sintaxis / Tipos)', `${report.quality_metric.confirmed_errors}`],
    ['Errores Potenciales', `${report.quality_metric.potential_errors}`],
    ['Malas Prácticas / Mantenibilidad', `${report.quality_metric.bad_practices}`],
    ['Riesgos de Seguridad Detectados', `${report.quality_metric.security_risks}`],
    ['Evaluación Indicios de IA', `${report.ai_assessment.classification} (Score heurístico: ${report.ai_assessment.heuristic_score})`],
    ['Herramientas Empleadas', report.tools_used.join(', ')]
  ];

  autoTable(doc, {
    startY: 60,
    head: [['Métrica de Auditoría', 'Valor Registrado']],
    body: summaryData,
    theme: 'grid',
    headStyles: { fillColor: [30, 58, 95], textColor: [255, 255, 255], fontStyle: 'bold' },
    styles: { fontSize: 9, cellPadding: 2.5 }
  });

  // 3. Evaluación de Indicios de IA
  let currentY = (doc as any).lastAutoTable.finalY + 12;
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('2. Análisis de Procedencia e Indicios de IA', 14, currentY);

  doc.setFontSize(9);
  doc.setFont('helvetica', 'italic');
  doc.setTextColor(100, 116, 139);
  currentY += 6;
  doc.text(
    'Advertencia: El análisis de procedencia es orientativo. No constituye prueba definitiva de autoría.',
    14,
    currentY
  );

  const aiDetails = [
    ['Clasificación Resultante', report.ai_assessment.classification],
    ['Puntaje Heurístico (No Calibrado)', `${report.ai_assessment.heuristic_score} / 100`],
    ['Proveedor / Motor de Análisis', report.ai_assessment.provider_used || 'Heurísticas Locales'],
    ['Explicaciones Alternativas', report.ai_assessment.alternative_explanations || 'Código estructurado estándar.'],
    ['Revisión Humana Recomendada', report.ai_assessment.human_review_recommendation || 'Verificar autoría en entrevista o historial Git.']
  ];

  autoTable(doc, {
    startY: currentY + 4,
    body: aiDetails,
    theme: 'plain',
    styles: { fontSize: 8.5, cellPadding: 2 },
    columnStyles: { 0: { fontStyle: 'bold', cellWidth: 60 } }
  });

  // 4. Detalle de Hallazgos
  currentY = (doc as any).lastAutoTable.finalY + 12;
  if (currentY > 240) {
    doc.addPage();
    currentY = 20;
  }

  doc.setTextColor(15, 23, 42);
  doc.setFontSize(14);
  doc.setFont('helvetica', 'bold');
  doc.text('3. Registro Exhaustivo de Hallazgos', 14, currentY);

  const getCategorySpanish = (cat: string) => {
    const map: Record<string, string> = {
      'ERROR': 'ERROR',
      'BAD_PRACTICE': 'MALA PRÁCTICA',
      'SECURITY': 'SEGURIDAD',
      'MAINTAINABILITY': 'MANTENIBILIDAD',
      'READABILITY': 'LEGIBILIDAD'
    };
    return map[cat.toUpperCase()] || cat;
  };

  const getSeveritySpanish = (sev: string) => {
    const map: Record<string, string> = {
      'CRITICAL': 'CRÍTICA',
      'HIGH': 'ALTA',
      'MEDIUM': 'MEDIA',
      'LOW': 'BAJA',
      'INFO': 'INFO'
    };
    return map[sev.toUpperCase()] || sev;
  };

  const findingsTableData = report.findings.map(f => [
    f.id,
    getCategorySpanish(f.category),
    getSeveritySpanish(f.severity),
    `${f.file}:${f.line || '-'}`,
    f.title,
    f.description,
    f.recommendation
  ]);

  if (findingsTableData.length > 0) {
    autoTable(doc, {
      startY: currentY + 6,
      head: [['ID', 'Cat.', 'Severidad', 'Ubicación', 'Regla / Título', 'Descripción', 'Recomendación']],
      body: findingsTableData,
      theme: 'striped',
      headStyles: { fillColor: [15, 23, 42], textColor: [255, 255, 255] },
      styles: { fontSize: 7.5, cellPadding: 2 },
      columnStyles: {
        0: { cellWidth: 18 },
        1: { cellWidth: 16 },
        2: { cellWidth: 16 },
        3: { cellWidth: 22 },
        4: { cellWidth: 30 },
        5: { cellWidth: 44 },
        6: { cellWidth: 44 }
      }
    });
  } else {
    doc.setFontSize(10);
    doc.setFont('helvetica', 'normal');
    doc.setTextColor(22, 163, 74);
    doc.text('No se identificaron problemas ni malas prácticas en el código analizado.', 14, currentY + 10);
  }

  // 5. Conclusiones y Metodología
  const pageCount = (doc as any).internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.setTextColor(148, 163, 184);
    doc.text(
      `CodeAudit AI - SI806U Universidad Nacional de Ingeniería | Página ${i} de ${pageCount}`,
      14,
      290
    );
  }

  // Descargar archivo
  doc.save(`CodeAudit_Report_${new Date().toISOString().slice(0, 10)}.pdf`);
}
