import React, { useState, useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { CodeInputSection } from './components/CodeInputSection';
import { DashboardView } from './components/DashboardView';
import { FindingsViewer } from './components/FindingsViewer';
import { AIDetectorView } from './components/AIDetectorView';
import { DemoLab } from './components/DemoLab';
import { MethodologyView } from './components/MethodologyView';
import { apiService } from './services/api';
import { AuditReport, SystemHealth } from './types';

export function App() {
  const [currentTab, setCurrentTab] = useState<string>('dashboard');
  const [report, setReport] = useState<AuditReport | null>(null);
  const [health, setHealth] = useState<SystemHealth | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    apiService.getHealth()
      .then(h => setHealth(h))
      .catch(err => console.error('Error fetching backend health:', err));
  }, []);

  const handleAnalysisComplete = (newReport: AuditReport) => {
    setReport(newReport);
    setCurrentTab('dashboard');
  };

  return (
    <div className="flex min-h-screen bg-[#F8FAFC]">
      {/* Sidebar Navigation */}
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        health={health}
      />

      {/* Main Container */}
      <main className="flex-1 flex flex-col min-w-0 overflow-y-auto max-h-screen">
        {/* Top Header */}
        <header className="h-16 bg-white border-b border-slate-200 px-8 flex items-center justify-between sticky top-0 z-10">
          <div>
            <h1 className="text-base font-bold text-slate-800">
              {currentTab === 'dashboard' && 'Dashboard de Resultados'}
              {currentTab === 'editor' && 'Nuevo Análisis de Código'}
              {currentTab === 'demo-lab' && 'Laboratorio de Pruebas'}
              {currentTab === 'ai-detector' && 'Análisis de Indicios de IA'}
              {currentTab === 'findings' && 'Visor Exhaustivo de Hallazgos'}
              {currentTab === 'methodology' && 'Metodología & Arquitectura'}
            </h1>
          </div>

          <div className="flex items-center space-x-3 text-xs">
            <span className="text-slate-500">Curso SI806U</span>
            <span className="w-1 h-1 rounded-full bg-slate-300" />
            <span className="text-slate-800 font-semibold">Universidad Nacional de Ingeniería</span>
          </div>
        </header>

        {/* Dynamic Tab Body */}
        <div className="p-8">
          {currentTab === 'dashboard' && (
            <DashboardView
              report={report}
              onNavigateToFindings={() => setCurrentTab('findings')}
              onNavigateToDemo={() => setCurrentTab('demo-lab')}
            />
          )}

          {currentTab === 'editor' && (
            <div className="max-w-4xl mx-auto">
              <CodeInputSection
                onAnalysisComplete={handleAnalysisComplete}
                isLoading={isLoading}
                setIsLoading={setIsLoading}
              />
            </div>
          )}

          {currentTab === 'demo-lab' && (
            <DemoLab
              onSelectReport={handleAnalysisComplete}
              setIsLoading={setIsLoading}
            />
          )}

          {currentTab === 'ai-detector' && (
            <AIDetectorView assessment={report?.ai_assessment || null} />
          )}

          {currentTab === 'findings' && (
            <FindingsViewer findings={report?.findings || []} />
          )}

          {currentTab === 'methodology' && (
            <MethodologyView />
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
