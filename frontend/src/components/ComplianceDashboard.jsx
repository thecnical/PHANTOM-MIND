/**
 * PHANTOM MIND v5.0 - Compliance Dashboard
 * Compliance reporting for SOC2, ISO27001, NIST CSF, PCI DSS
 */

import React, { useState, useEffect } from 'react';
import { FileCheck, TrendingUp, AlertTriangle, Calendar } from 'lucide-react';

const ComplianceDashboard = ({ tenantId }) => {
  const [reports, setReports] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedFramework, setSelectedFramework] = useState('soc2');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (tenantId) {
      fetchData();
    }
  }, [tenantId]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [reportsRes, statsRes] = await Promise.all([
        fetch(`/api/compliance/reports?tenant_id=${tenantId}`),
        fetch('/api/compliance/stats')
      ]);

      if (!reportsRes.ok || !statsRes.ok) {
        throw new Error('HTTP error');
      }

      const [reportsData, statsData] = await Promise.all([
        reportsRes.json(),
        statsRes.json()
      ]);

      setReports(reportsData);
      setStats(statsData);
    } catch (err) {
      console.error('Error fetching compliance data:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const generateReport = async (framework) => {
    try {
      const response = await fetch(`/api/compliance/reports?framework=${framework}&tenant_id=${tenantId}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      fetchData();
    } catch (err) {
      console.error('Error generating report:', err);
    }
  };

  if (loading) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-8">Loading...</div>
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

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <FileCheck className="w-5 h-5" />
          Compliance Dashboard
        </h3>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-4 gap-2 mb-4">
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-cyan-400 font-bold">{stats.total_reports_generated}</div>
            <div className="text-gray-400 text-xs">Reports</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-green-400 font-bold">{stats.average_compliance_score.toFixed(1)}%</div>
            <div className="text-gray-400 text-xs">Avg Score</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-purple-400 font-bold">{stats.frameworks_monitored}</div>
            <div className="text-gray-400 text-xs">Frameworks</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-yellow-400 font-bold">{stats.active_controls}</div>
            <div className="text-gray-400 text-xs">Controls</div>
          </div>
        </div>
      )}

      {/* Framework Selection */}
      <div className="flex gap-2 mb-4">
        {['soc2', 'iso27001', 'nist_csf', 'pci_dss'].map((fw) => (
          <button
            key={fw}
            onClick={() => setSelectedFramework(fw)}
            className={`px-3 py-1 rounded text-sm ${
              selectedFramework === fw ? 'bg-cyan-600 text-white' : 'bg-gray-800 text-gray-300'
            }`}
          >
            {fw.toUpperCase()}
          </button>
        ))}
      </div>

      {/* Generate Report Button */}
      <button
        onClick={() => generateReport(selectedFramework)}
        className="w-full bg-cyan-600 hover:bg-cyan-700 text-white px-4 py-2 rounded mb-4 flex items-center justify-center gap-2"
      >
        <FileCheck className="w-4 h-4" />
        Generate {selectedFramework.toUpperCase()} Report
      </button>

      {/* Recent Reports */}
      <div>
        <h4 className="text-white font-bold text-sm mb-2">Recent Reports</h4>
        {reports.length === 0 ? (
          <div className="text-gray-400 text-sm">No reports generated yet</div>
        ) : (
          <div className="space-y-2">
            {reports.slice(0, 3).map((report) => (
              <div key={report.report_id} className="bg-gray-800 rounded p-3">
                <div className="flex justify-between items-start">
                  <div>
                    <div className="text-white font-bold text-sm">{report.framework.value}</div>
                    <div className="text-gray-400 text-xs">
                      {new Date(report.generated_at).toLocaleString()}
                    </div>
                  </div>
                  <div className={`text-lg font-bold ${
                    report.overall_score >= 90 ? 'text-green-400' :
                    report.overall_score >= 70 ? 'text-yellow-400' :
                    'text-red-400'
                  }`}>
                    {report.overall_score.toFixed(0)}%
                  </div>
                </div>
                <div className="flex gap-4 mt-2 text-xs text-gray-400">
                  <span>{report.controls_compliant} compliant</span>
                  <span>{report.controls_non_compliant} non-compliant</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ComplianceDashboard;
