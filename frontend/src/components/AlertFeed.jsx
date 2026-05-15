/**
 * PHANTOM MIND v2.0 - Alert Feed Component
 * Display security alerts
 */

import React, { useState } from 'react';
import { AlertTriangle, Check, Bell, Download, Volume2 } from 'lucide-react';

export default function AlertFeed({ alerts = [], onAcknowledge }) {
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [autoScroll, setAutoScroll] = useState(true);

  const severityColors = {
    IMMINENT: 'bg-red-600 border-red-400',
    CRITICAL: 'bg-red-500 border-red-400',
    WARNING: 'bg-orange-500 border-orange-400',
    INFO: 'bg-blue-500 border-blue-400',
  };

  const severityCounts = alerts.reduce((acc, alert) => {
    acc[alert.level] = (acc[alert.level] || 0) + 1;
    return acc;
  }, {});

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <Bell className="w-5 h-5 mr-2" />
          Alert Feed
        </h2>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setSoundEnabled(!soundEnabled)}
            className={`p-1 rounded ${soundEnabled ? 'text-cyan-400' : 'text-gray-500'}`}
          >
            <Volume2 className="w-4 h-4" />
          </button>
          <button
            onClick={() => setAutoScroll(!autoScroll)}
            className={`p-1 rounded ${autoScroll ? 'text-cyan-400' : 'text-gray-500'}`}
          >
            <span className="text-xs">Auto</span>
          </button>
        </div>
      </div>

      <div className="flex space-x-2 mb-4">
        {['IMMINENT', 'CRITICAL', 'WARNING', 'INFO'].map((level) => (
          <div key={level} className="flex items-center space-x-1">
            <span className="text-xs text-gray-400">{level}:</span>
            <span className="text-xs font-mono">{severityCounts[level] || 0}</span>
          </div>
        ))}
      </div>

      <div className="space-y-2 max-h-64 overflow-y-auto">
        {alerts.slice(0, 10).map((alert, idx) => (
          <div
            key={idx}
            className={`border-l-4 p-3 rounded bg-gray-900 ${severityColors[alert.level] || 'border-gray-500'}`}
          >
            <div className="flex items-center justify-between mb-1">
              <span className="text-xs font-semibold text-white">{alert.level}</span>
              {!alert.acknowledged && (
                <button
                  onClick={() => onAcknowledge && onAcknowledge(alert)}
                  className="p-1 hover:bg-gray-700 rounded"
                  title="Acknowledge"
                >
                  <Check className="w-4 h-4 text-green-400" />
                </button>
              )}
            </div>
            <p className="text-sm text-gray-300">{alert.message}</p>
            <div className="flex items-center justify-between mt-2">
              <span className="text-xs text-gray-500">{alert.timestamp}</span>
              {alert.attacker_id && (
                <span className="text-xs text-cyan-400 font-mono">{alert.attacker_id}</span>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-3 border-t border-gray-700 flex items-center justify-between">
        <span className="text-xs text-gray-400">Total: {alerts.length}</span>
        <button className="flex items-center space-x-1 text-xs text-cyan-400 hover:text-cyan-300">
          <Download className="w-3 h-3" />
          <span>Export</span>
        </button>
      </div>
    </div>
  );
}
