/**
 * PHANTOM MIND v4.0 - SIEM Status Component
 * Show SIEM connection status and controls
 */

import React, { useState, useEffect } from 'react';
import { Activity, Server, Cloud, CheckCircle, XCircle, RefreshCw } from 'lucide-react';

const SIEMStatus = () => {
  const [status, setStatus] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStatus();
  }, []);

  const fetchStatus = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/siem/status');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setStatus(data);
    } catch (err) {
      console.error('Error fetching SIEM status:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const testConnections = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/siem/test', { method: 'POST' });
      if (response.ok) {
        const data = await response.json();
        setStatus(prev => ({ ...prev, connections: data }));
      }
    } catch (err) {
      console.error('Error testing SIEM:', err);
    } finally {
      setLoading(false);
    }
  };

  const downloadSplunkDashboard = async () => {
    try {
      const response = await fetch('/api/siem/dashboards/splunk');
      if (response.ok) {
        const data = await response.json();
        const blob = new Blob([data.content], { type: 'application/xml' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = data.filename;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Error downloading dashboard:', err);
    }
  };

  const downloadKibanaDashboard = async () => {
    try {
      const response = await fetch('/api/siem/dashboards/kibana');
      if (response.ok) {
        const data = await response.json();
        const blob = new Blob([JSON.stringify(data.content, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = data.filename;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Error downloading dashboard:', err);
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Cloud className="w-5 h-5" />
          SIEM Integration
        </h3>
        <button
          onClick={testConnections}
          disabled={loading}
          className="bg-gray-700 hover:bg-gray-600 text-white px-2 py-1 rounded flex items-center gap-1 text-sm"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Test
        </button>
      </div>

      {loading ? (
        <div className="text-gray-400 text-center py-4">Loading...</div>
      ) : error ? (
        <div className="text-red-400 text-center py-4">Error: {error}</div>
      ) : (
        <div className="space-y-3">
          {/* Splunk Status */}
          {status.connections?.splunk && (
            <div className="bg-gray-800 rounded p-3">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <Server className="w-4 h-4 text-green-400" />
                  <span className="text-white font-bold">Splunk</span>
                </div>
                {status.connections.splunk.connected ? (
                  <span className="text-green-400 text-sm flex items-center gap-1">
                    <CheckCircle className="w-4 h-4" /> Connected
                  </span>
                ) : (
                  <span className="text-red-400 text-sm flex items-center gap-1">
                    <XCircle className="w-4 h-4" /> Disconnected
                  </span>
                )}
              </div>
              {status.connections.splunk.connected && (
                <div className="text-gray-400 text-sm">
                  Latency: {status.connections.splunk.latency_ms}ms
                </div>
              )}
              <button
                onClick={downloadSplunkDashboard}
                disabled={!status.connections.splunk.connected}
                className="mt-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:text-gray-500 text-white px-3 py-1 rounded text-sm"
              >
                Download Dashboard
              </button>
            </div>
          )}

          {/* ELK Status */}
          {status.connections?.elk && (
            <div className="bg-gray-800 rounded p-3">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <Server className="w-4 h-4 text-blue-400" />
                  <span className="text-white font-bold">Elasticsearch</span>
                </div>
                {status.connections.elk.connected ? (
                  <span className="text-green-400 text-sm flex items-center gap-1">
                    <CheckCircle className="w-4 h-4" /> Connected
                  </span>
                ) : (
                  <span className="text-red-400 text-sm flex items-center gap-1">
                    <XCircle className="w-4 h-4" /> Disconnected
                  </span>
                )}
              </div>
              {status.connections.elk.error_message && (
                <div className="text-red-400 text-sm">
                  Error: {status.connections.elk.error_message}
                </div>
              )}
              <button
                onClick={downloadKibanaDashboard}
                disabled={!status.connections.elk.connected}
                className="mt-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:text-gray-500 text-white px-3 py-1 rounded text-sm"
              >
                Download Dashboard
              </button>
            </div>
          )}

          {/* SIEM Config */}
          <div className="bg-gray-800 rounded p-3">
            <div className="text-gray-400 text-sm mb-1">SIEM Mode</div>
            <div className="text-white font-bold capitalize">{status.siem_enabled || 'none'}</div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SIEMStatus;
