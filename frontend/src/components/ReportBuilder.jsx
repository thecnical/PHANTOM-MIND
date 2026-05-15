/**
 * PHANTOM MIND v4.0 - Report Builder
 * Generate and download professional penetration test reports
 */

import React, { useState } from 'react';
import { FileText, Download, AlertTriangle, Shield } from 'lucide-react';

const ReportBuilder = ({ sessionId, tenantId }) => {
  const [generating, setGenerating] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);

  const generateReport = async () => {
    setGenerating(true);
    setError(null);

    try {
      const response = await fetch(`/api/reports/generate/${sessionId}?tenant_id=${tenantId}`, {
        method: 'POST'
      });

      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setReport(data);
    } catch (err) {
      console.error('Error generating report:', err);
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  const downloadPDF = async () => {
    if (!report) return;

    try {
      const response = await fetch(`/api/reports/${report.report_id}/pdf`);
      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `phantom_mind_report_${report.report_id}.pdf`;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Error downloading PDF:', err);
      setError('PDF download failed');
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <FileText className="w-5 h-5" />
          Report Builder
        </h3>
      </div>

      <div className="space-y-3">
        <div className="bg-gray-800 rounded p-3">
          <div className="text-gray-400 text-sm mb-1">Session ID</div>
          <div className="text-white font-mono">{sessionId || 'Select a session'}</div>
        </div>

        <button
          onClick={generateReport}
          disabled={generating || !sessionId}
          className="w-full bg-cyan-600 hover:bg-cyan-700 disabled:bg-gray-600 text-white px-4 py-2 rounded flex items-center justify-center gap-2"
        >
          {generating ? 'Generating...' : (
            <>
              <FileText className="w-4 h-4" />
              Generate Report
            </>
          )}
        </button>

        {error && (
          <div className="bg-red-900/50 border border-red-500 rounded p-2 text-red-400 text-sm">
            {error}
          </div>
        )}

        {report && (
          <div className="bg-gray-800 rounded p-3">
            <div className="flex items-center justify-between mb-2">
              <div>
                <div className="text-white font-bold">{report.report_id}</div>
                <div className="text-gray-400 text-sm">
                  {new Date(report.generated_at).toLocaleString()}
                </div>
              </div>
              <div className={`px-2 py-1 rounded text-xs font-bold ${
                report.risk_rating === 'CRITICAL' ? 'bg-red-600 text-white' :
                report.risk_rating === 'HIGH' ? 'bg-orange-600 text-white' :
                report.risk_rating === 'MEDIUM' ? 'bg-yellow-600 text-white' :
                'bg-green-600 text-white'
              }`}>
                {report.risk_rating}
              </div>
            </div>
            <div className="text-gray-400 text-sm mb-3">
              {report.findings_count} findings detected
            </div>
            <button
              onClick={downloadPDF}
              className="w-full bg-gray-700 hover:bg-gray-600 text-white px-3 py-2 rounded flex items-center justify-center gap-2 text-sm"
            >
              <Download className="w-4 h-4" />
              Download PDF
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ReportBuilder;
