/**
 * PHANTOM MIND v3.0 - IOC Exporter
 * Live list of all generated IOCs
 * Export formats: STIX 2.1, MISP, CSV, PDF
 * One-click copy individual IOC
 * Bulk export with date range filter
 * Auto-refresh every 30 seconds
 */

import React, { useState, useEffect } from 'react';
import { Download, Copy, RefreshCw, FileText, Database, FileJson } from 'lucide-react';

const IOCExporter = ({ mockMode = false }) => {
  const [iocs, setIOCs] = useState([]);
  const [selectedFormat, setSelectedFormat] = useState('stix');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [lastRefresh, setLastRefresh] = useState(null);
  const [copiedId, setCopiedId] = useState(null);

  // Mock data for development
  const mockIOCs = [
    {
      id: 'indicator--1',
      type: 'indicator',
      pattern: "[network-traffic:src_ref.value = '192.168.1.100']",
      ip_address: '192.168.1.100',
      user_agent: 'nmap/7.80',
      tool_guess: 'nmap',
      threat_score: 0.8,
      kill_chain_phase: 'RECON',
      created: '2024-01-01T10:00:00'
    },
    {
      id: 'indicator--2',
      type: 'indicator',
      pattern: "[network-traffic:src_ref.value = '10.0.0.50']",
      ip_address: '10.0.0.50',
      user_agent: 'masscan/1.3.2',
      tool_guess: 'masscan',
      threat_score: 0.9,
      kill_chain_phase: 'EXPLOIT',
      created: '2024-01-01T11:00:00'
    },
    {
      id: 'indicator--3',
      type: 'indicator',
      pattern: "[network-traffic:src_ref.value = '203.0.113.10']",
      ip_address: '203.0.113.10',
      user_agent: 'python-requests/2.28.0',
      tool_guess: 'custom',
      threat_score: 0.6,
      kill_chain_phase: 'C2',
      created: '2024-01-01T12:00:00'
    },
  ];

  useEffect(() => {
    if (mockMode) {
      setIOCs(mockIOCs);
      setLastRefresh(new Date());
    } else {
      fetchIOCs();
      const interval = setInterval(fetchIOCs, 30000);
      return () => clearInterval(interval);
    }
  }, [mockMode, selectedFormat, startDate, endDate]);

  const fetchIOCs = () => {
    if (!mockMode) {
      let url = '/api/ioc/';
      const params = new URLSearchParams();
      if (startDate) params.append('start_date', startDate);
      if (endDate) params.append('end_date', endDate);
      if (params.toString()) url += `?${params.toString()}`;

      fetch(url)
        .then(res => res.json())
        .then(data => {
          setIOCs(data);
          setLastRefresh(new Date());
        })
        .catch(err => console.error('Error fetching IOCs:', err));
    } else {
      setLastRefresh(new Date());
    }
  };

  const handleCopy = (ioc) => {
    const text = `${ioc.ip_address} - ${ioc.tool_guess} - ${ioc.kill_chain_phase}`;
    navigator.clipboard.writeText(text);
    setCopiedId(ioc.id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleExport = async () => {
    let url = '/api/ioc/export/stix';
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    if (params.toString()) url += `?${params.toString()}`;

    if (mockMode) {
      const exportData = {
        type: 'bundle',
        id: `bundle--${Date.now()}`,
        objects: iocs
      };
      downloadFile(exportData, `iocs_${selectedFormat}_${Date.now()}.json`);
    } else {
      fetch(url)
        .then(res => res.json())
        .then(data => {
          downloadFile(data, `iocs_${selectedFormat}_${Date.now()}.json`);
        })
        .catch(err => console.error('Error exporting IOCs:', err));
    }
  };

  const downloadFile = (data, filename) => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const getThreatColor = (score) => {
    if (score >= 0.8) return 'text-red-400';
    if (score >= 0.6) return 'text-orange-400';
    if (score >= 0.4) return 'text-yellow-400';
    return 'text-green-400';
  };

  const getFormatIcon = (format) => {
    switch (format) {
      case 'stix':
        return <FileJson className="w-4 h-4" />;
      case 'misp':
        return <Database className="w-4 h-4" />;
      case 'csv':
        return <FileText className="w-4 h-4" />;
      default:
        return <FileJson className="w-4 h-4" />;
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Database className="w-5 h-5" />
          IOC Exporter
        </h3>
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-400">
            Last refresh: {lastRefresh ? lastRefresh.toLocaleTimeString() : 'Never'}
          </span>
          <button
            onClick={fetchIOCs}
            className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
            title="Refresh"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="grid grid-cols-4 gap-2 mb-4">
        <div>
          <label className="text-gray-400 text-xs block mb-1">Start Date</label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="w-full bg-gray-800 text-white px-2 py-1 rounded text-sm"
          />
        </div>
        <div>
          <label className="text-gray-400 text-xs block mb-1">End Date</label>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="w-full bg-gray-800 text-white px-2 py-1 rounded text-sm"
          />
        </div>
        <div>
          <label className="text-gray-400 text-xs block mb-1">Export Format</label>
          <select
            value={selectedFormat}
            onChange={(e) => setSelectedFormat(e.target.value)}
            className="w-full bg-gray-800 text-white px-2 py-1 rounded text-sm"
          >
            <option value="stix">STIX 2.1</option>
            <option value="misp">MISP</option>
            <option value="csv">CSV</option>
            <option value="pdf">PDF</option>
          </select>
        </div>
        <div className="flex items-end">
          <button
            onClick={handleExport}
            className="w-full bg-cyan-600 hover:bg-cyan-700 text-white px-3 py-1 rounded flex items-center justify-center gap-2 text-sm"
          >
            <Download className="w-4 h-4" />
            Export All
          </button>
        </div>
      </div>

      {/* IOC List */}
      <div className="space-y-2 max-h-64 overflow-y-auto">
        {iocs.length === 0 ? (
          <div className="text-gray-400 text-center py-8">No IOCs found</div>
        ) : (
          iocs.map((ioc) => (
            <div
              key={ioc.id}
              className="bg-gray-800 rounded p-3 flex justify-between items-center"
            >
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-white font-mono text-sm">{ioc.ip_address}</span>
                  <span className="text-gray-400 text-xs">{ioc.tool_guess}</span>
                  <span className={`text-xs font-bold ${getThreatColor(ioc.threat_score)}`}>
                    {(ioc.threat_score * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="text-gray-400 text-xs">{ioc.kill_chain_phase}</div>
                <div className="text-gray-500 text-xs mt-1 font-mono">{ioc.pattern}</div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleCopy(ioc)}
                  className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
                  title="Copy IOC"
                >
                  {copiedId === ioc.id ? (
                    <span className="text-green-400 text-xs">Copied!</span>
                  ) : (
                    <Copy className="w-4 h-4" />
                  )}
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Stats */}
      <div className="mt-4 grid grid-cols-3 gap-2 text-center text-sm">
        <div className="bg-gray-800 rounded p-2">
          <div className="text-cyan-400 font-bold">{iocs.length}</div>
          <div className="text-gray-400 text-xs">Total IOCs</div>
        </div>
        <div className="bg-gray-800 rounded p-2">
          <div className="text-red-400 font-bold">
            {iocs.filter(i => i.threat_score >= 0.8).length}
          </div>
          <div className="text-gray-400 text-xs">High Threat</div>
        </div>
        <div className="bg-gray-800 rounded p-2">
          <div className="text-yellow-400 font-bold">
            {iocs.filter(i => i.threat_score >= 0.6 && i.threat_score < 0.8).length}
          </div>
          <div className="text-gray-400 text-xs">Medium Threat</div>
        </div>
      </div>
    </div>
  );
};

export default IOCExporter;
