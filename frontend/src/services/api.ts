import { AuditReport, SystemHealth, DemoCase } from '../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const apiService = {
  async getHealth(): Promise<SystemHealth> {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error('Error al conectar con el backend');
    return res.json();
  },

  async getDemoCases(): Promise<DemoCase[]> {
    const res = await fetch(`${API_BASE}/demo-cases`);
    if (!res.ok) throw new Error('Error al cargar casos de demostración');
    return res.json();
  },

  async analyzeCode(code: string, language: string = 'python', filename: string = 'snippet.py'): Promise<AuditReport> {
    const res = await fetch(`${API_BASE}/analyze/code`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, language, filename }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Error en análisis' }));
      throw new Error(err.detail || 'Fallo al procesar el código');
    }
    return res.json();
  },

  async analyzeFiles(files: File[]): Promise<AuditReport> {
    const formData = new FormData();
    files.forEach(f => formData.append('files', f));
    const res = await fetch(`${API_BASE}/analyze/files`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Error al analizar archivos' }));
      throw new Error(err.detail || 'Fallo en la carga de archivos');
    }
    return res.json();
  },

  async analyzeProjectZip(zipFile: File): Promise<AuditReport> {
    const formData = new FormData();
    formData.append('file', zipFile);
    const res = await fetch(`${API_BASE}/analyze/project`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Error al analizar archivo ZIP' }));
      throw new Error(err.detail || 'Fallo al procesar el proyecto ZIP');
    }
    return res.json();
  }
};
