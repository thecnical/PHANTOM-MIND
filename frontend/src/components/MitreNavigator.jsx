/**
 * PHANTOM MIND v4.0 - MITRE Navigator Component
 * Display ATT&CK coverage and download navigator layer
 */

import React, { useState, useEffect } from 'react';
import { Download, Target, Shield, Activity } from 'lucide-react';

const MitreNavigator = ({ sessionId }) => {
  const [coverage, setCoverage] = useState(null);
  const [tactics, setTactics] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (sessionId) {
      fetchCoverage();
    }
  }, [sessionId]);

  const fetchCoverage = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/mitre/coverage/${sessionId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setCoverage(data);
      
      const tacticsResponse = await fetch(`/api/mitre/session/${sessionId}`);
      if (!tacticsResponse.ok) throw new Error(`HTTP ${tacticsResponse.status}`);
      const tacticsData = await tacticsResponse.json();
      setTactics(tacticsData.tactics_in_order || []);
    } catch (err) {
      console.error('Error fetching MITRE coverage:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadNavigatorLayer = async () => {
    try {
      const response = await fetch(`/api/mitre/navigator/${sessionId}`);
      if (response.ok) {
        const data = await response.json();
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `mitre_navigator_${sessionId}.json`;
        a.click();
        URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Error downloading navigator layer:', err);
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Target className="w-5 h-5" />
          MITRE ATT&CK Coverage
        </h3>
        <button
          onClick={downloadNavigatorLayer}
          disabled={!coverage}
          className="bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:text-gray-500 text-white px-3 py-1 rounded flex items-center gap-2 text-sm"
        >
          <Download className="w-4 h-4" />
          Navigator JSON
        </button>
      </div>

      {loading ? (
        <div className="text-gray-400 text-center py-4">Loading...</div>
      ) : error ? (
        <div className="text-red-400 text-center py-4">Error: {error}</div>
      ) : !coverage ? (
        <div className="text-gray-400 text-center py-4">No session selected</div>
      ) : (
        <>
          <div className="mb-4">
            <div className="flex justify-between text-sm mb-1">
              <span className="text-gray-400">Detection Coverage</span>
              <span className="text-cyan-400 font-bold">{coverage.coverage_percentage.toFixed(1)}%</span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div
                className="bg-cyan-500 h-2 rounded-full transition-all"
                style={{ width: `${Math.min(coverage.coverage_percentage, 100)}%` }}
              />
            </div>
            <div className="grid grid-cols-3 gap-2 mt-3 text-center text-sm">
              <div className="bg-gray-800 rounded p-2">
                <div className="text-green-400 font-bold">{coverage.detected}</div>
                <div className="text-gray-400 text-xs">Detected</div>
              </div>
              <div className="bg-gray-800 rounded p-2">
                <div className="text-red-400 font-bold">{coverage.missed}</div>
                <div className="text-gray-400 text-xs">Missed</div>
              </div>
              <div className="bg-gray-800 rounded p-2">
                <div className="text-white font-bold">{coverage.total_techniques}</div>
                <div className="text-gray-400 text-xs">Total</div>
              </div>
            </div>
          </div>

          {/* Tactic Chain */}
          {tactics.length > 0 && (
            <div>
              <h4 className="text-white font-bold text-sm mb-2">Tactic Chain</h4>
              <div className="flex flex-wrap gap-2">
                {tactics.map((tactic, idx) => (
                  <div key={idx} className="flex items-center gap-1">
                    <div className="bg-cyan-900/50 text-cyan-400 px-3 py-1 rounded text-xs font-bold">
                      {tactic}
                    </div>
                    {idx < tactics.length - 1 && (
                      <Activity className="w-3 h-3 text-gray-500" />
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default MitreNavigator;
