/**
 * PHANTOM MIND v5.0 - Threat Intelligence Feed
 * Real-time threat intelligence from NVD, CISA KEV, and MITRE ATT&CK
 */

import React, { useState, useEffect } from 'react';
import { AlertTriangle, Shield, RefreshCw, Search } from 'lucide-react';

const ThreatIntelFeed = () => {
  const [feed, setFeed] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchFeed();
  }, []);

  const fetchFeed = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/intel/feed');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setFeed(data);
    } catch (err) {
      console.error('Error fetching threat intel feed:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-8">Loading threat intelligence...</div>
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

  if (!feed) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-8">No threat intelligence available</div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <AlertTriangle className="w-5 h-5" />
          Threat Intelligence Feed
        </h3>
        <button
          onClick={fetchFeed}
          disabled={loading}
          className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
          title="Refresh"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <div className="space-y-4">
        {/* High Priority CVEs */}
        {feed.high_priority_cves.length > 0 && (
          <div className="bg-red-900/20 border border-red-500/30 rounded p-3">
            <h4 className="text-red-400 font-bold text-sm mb-2 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4" />
              High Priority CVEs ({feed.high_priority_cves.length})
            </h4>
            <div className="space-y-1">
              {feed.high_priority_cves.slice(0, 5).map((cve, idx) => (
                <div key={idx} className="text-red-300 text-sm">{cve}</div>
              ))}
            </div>
          </div>
        )}

        {/* Recent CVEs */}
        {feed.cves.length > 0 && (
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2">Recent CVEs</h4>
            <div className="space-y-2">
              {feed.cves.slice(0, 3).map((cve, idx) => (
                <div key={idx} className="bg-gray-700 rounded p-2">
                  <div className="flex justify-between items-start">
                    <div className="text-white font-bold text-sm">{cve.cve_id}</div>
                    <div className={`text-xs px-2 py-1 rounded ${
                      cve.severity === 'CRITICAL' ? 'bg-red-600 text-white' :
                      cve.severity === 'HIGH' ? 'bg-orange-600 text-white' :
                      cve.severity === 'MEDIUM' ? 'bg-yellow-600 text-white' :
                      'bg-green-600 text-white'
                    }`}>
                      {cve.severity}
                    </div>
                  </div>
                  <div className="text-gray-400 text-xs mt-1">CVSS: {cve.cvss_score.toFixed(1)}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Threat Actors */}
        {feed.threat_actors.length > 0 && (
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2 flex items-center gap-2">
              <Shield className="w-4 h-4" />
              Threat Actors
            </h4>
            <div className="space-y-2">
              {feed.threat_actors.slice(0, 3).map((actor, idx) => (
                <div key={idx} className="bg-gray-700 rounded p-2">
                  <div className="text-white font-bold text-sm">{actor.name}</div>
                  <div className="text-gray-400 text-xs">{actor.motivation} • {actor.sophistication}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* CISA KEV */}
        {feed.cisa_kev.length > 0 && (
          <div className="bg-gray-800 rounded p-3">
            <h4 className="text-white font-bold text-sm mb-2">CISA Known Exploited Vulnerabilities</h4>
            <div className="text-cyan-400 text-sm">{feed.cisa_kev.length} entries</div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ThreatIntelFeed;
