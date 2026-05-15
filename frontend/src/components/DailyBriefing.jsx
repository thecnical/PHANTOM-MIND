/**
 * PHANTOM MIND v5.0 - Daily Briefing
 * Daily security briefing with threat intel, compliance status, and recommendations
 */

import React, { useState, useEffect } from 'react';
import { Calendar, AlertTriangle, TrendingUp, CheckCircle } from 'lucide-react';

const DailyBriefing = ({ tenantId }) => {
  const [briefing, setBriefing] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (tenantId) {
      fetchBriefing();
    }
  }, [tenantId]);

  const fetchBriefing = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/compliance/briefings?tenant_id=${tenantId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setBriefing(data);
    } catch (err) {
      console.error('Error fetching briefing:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const generateBriefing = async () => {
    try {
      const response = await fetch(`/api/compliance/briefings?tenant_id=${tenantId}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setBriefing(data);
    } catch (err) {
      console.error('Error generating briefing:', err);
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
          <Calendar className="w-5 h-5" />
          Daily Security Briefing
        </h3>
        <button
          onClick={generateBriefing}
          className="bg-cyan-600 hover:bg-cyan-700 text-white px-3 py-1 rounded text-sm"
        >
          Generate New
        </button>
      </div>

      {!briefing ? (
        <div className="text-gray-400 text-center py-8">
          No briefing available. Click "Generate New" to create one.
        </div>
      ) : (
        <div className="space-y-4">
          {/* Summary */}
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2">Executive Summary</h4>
            <p className="text-gray-300 text-sm">{briefing.summary}</p>
          </div>

          {/* Critical Events */}
          {briefing.critical_events.length > 0 && (
            <div className="bg-red-900/20 border border-red-500/30 rounded p-3">
              <h4 className="text-red-400 font-bold text-sm mb-2 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                Critical Events
              </h4>
              <div className="space-y-1">
                {briefing.critical_events.map((event, idx) => (
                  <div key={idx} className="text-red-300 text-sm">• {event}</div>
                ))}
              </div>
            </div>
          )}

          {/* Threat Intel Summary */}
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2 flex items-center gap-2">
              <TrendingUp className="w-4 h-4" />
              Threat Intelligence
            </h4>
            <p className="text-gray-300 text-sm">{briefing.threat_intel_summary}</p>
          </div>

          {/* Compliance Status */}
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2">Compliance Status</h4>
            <div className="grid grid-cols-2 gap-2">
              {Object.entries(briefing.compliance_status).map(([fw, score]) => (
                <div key={fw} className="flex justify-between text-sm">
                  <span className="text-gray-400">{fw.toUpperCase()}</span>
                  <span className="text-cyan-400 font-bold">{score}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Recommendations */}
          {briefing.recommendations.length > 0 && (
            <div className="bg-gray-800 rounded p-3">
              <h4 className="text-white font-bold text-sm mb-2 flex items-center gap-2">
                <CheckCircle className="w-4 h-4" />
                Recommendations
              </h4>
              <div className="space-y-1">
                {briefing.recommendations.map((rec, idx) => (
                  <div key={idx} className="text-gray-300 text-sm">• {rec}</div>
                ))}
              </div>
            </div>
          )}

          <div className="text-gray-500 text-xs text-right">
            {briefing.date} • {new Date(briefing.generated_at).toLocaleString()}
          </div>
        </div>
      )}
    </div>
  );
};

export default DailyBriefing;
