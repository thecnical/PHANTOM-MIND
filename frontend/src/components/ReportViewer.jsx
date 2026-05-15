/**
 * PHANTOM MIND v4.0 - Report Viewer
 * View generated reports with findings and remediation
 */

import React, { useState, useEffect } from 'react';
import { FileText, AlertTriangle, Shield, CheckCircle } from 'lucide-react';

const ReportViewer = ({ reportId }) => {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (reportId) {
      fetchReport();
    }
  }, [reportId]);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/reports/${reportId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setReport(data);
    } catch (err) {
      console.error('Error fetching report:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-8">Loading report...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-red-400 text-center py-8">Error: {error}</div>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-8">Select a report to view</div>
      </div>
    );
  }

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'CRITICAL': return 'text-red-400 bg-red-900/50 border-red-500';
      case 'HIGH': return 'text-orange-400 bg-orange-900/50 border-orange-500';
      case 'MEDIUM': return 'text-yellow-400 bg-yellow-900/50 border-yellow-500';
      case 'LOW': return 'text-green-400 bg-green-900/50 border-green-500';
      default: return 'text-blue-400 bg-blue-900/50 border-blue-500';
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <FileText className="w-5 h-5" />
          Report Viewer
        </h3>
        <div className={`px-2 py-1 rounded text-xs font-bold ${
          report.risk_rating?.overall_rating === 'CRITICAL' ? 'bg-red-600 text-white' :
          report.risk_rating?.overall_rating === 'HIGH' ? 'bg-orange-600 text-white' :
          report.risk_rating?.overall_rating === 'MEDIUM' ? 'bg-yellow-600 text-white' :
          'bg-green-600 text-white'
        }`}>
          {report.risk_rating?.overall_rating}
        </div>
      </div>

      {/* Executive Summary */}
      <div className="bg-gray-800 rounded p-3 mb-4">
        <h4 className="text-white font-bold text-sm mb-2">Executive Summary</h4>
        <p className="text-gray-300 text-sm">{report.executive_summary}</p>
      </div>

      {/* Findings */}
      <div className="space-y-2">
        <h4 className="text-white font-bold text-sm mb-2">
          Findings ({report.findings?.length || 0})
        </h4>
        {report.findings?.map((finding) => (
          <div
            key={finding.finding_id}
            className={`border-l-4 rounded p-3 ${getSeverityColor(finding.severity)}`}
          >
            <div className="flex items-center justify-between mb-1">
              <div className="font-bold text-sm">{finding.technique_name}</div>
              <div className="text-xs font-bold">{finding.severity}</div>
            </div>
            <div className="text-xs opacity-80">{finding.technique_id}</div>
            <div className="text-sm mt-1">{finding.description}</div>
            <div className="text-sm mt-2 flex items-center gap-1">
              <Shield className="w-3 h-3" />
              <span>Fix: {finding.recommendation}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Risk Summary */}
      {report.risk_rating && (
        <div className="mt-4 bg-gray-800 rounded p-3">
          <h4 className="text-white font-bold text-sm mb-2">Risk Summary</h4>
          <div className="grid grid-cols-5 gap-2 text-center text-xs">
            {Object.entries(report.risk_rating.findings_count || {}).map(([sev, count]) => (
              <div key={sev} className="bg-gray-700 rounded p-2">
                <div className={`font-bold ${
                  sev === 'CRITICAL' ? 'text-red-400' :
                  sev === 'HIGH' ? 'text-orange-400' :
                  sev === 'MEDIUM' ? 'text-yellow-400' :
                  sev === 'LOW' ? 'text-green-400' :
                  'text-blue-400'
                }`}>{count}</div>
                <div className="text-gray-400">{sev}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ReportViewer;
