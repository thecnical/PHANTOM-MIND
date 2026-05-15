/**
 * PHANTOM MIND v4.0 - Tenant Stats Component
 * Shows API usage, sessions, storage, plan info
 */

import React, { useState, useEffect } from 'react';
import { Activity, Database, Zap, TrendingUp } from 'lucide-react';

const TenantStats = ({ tenantId }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (tenantId) {
      fetchStats();
    }
  }, [tenantId]);

  const fetchStats = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/admin/tenants/${tenantId}/stats`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setStats(data);
    } catch (err) {
      console.error('Error fetching tenant stats:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-4">Loading stats...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-red-400 text-center py-4">Error: {error}</div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-4">No stats available</div>
      </div>
    );
  }

  const storagePercentage = Math.min((stats.storage_used_mb / 10000) * 100, 100);
  const apiPercentage = Math.min((stats.api_calls_this_month / 10000) * 100, 100);

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <h3 className="text-cyan-400 font-bold mb-4 flex items-center gap-2">
        <Activity className="w-5 h-5" />
        Tenant Statistics
      </h3>

      <div className="grid grid-cols-2 gap-3 mb-4">
        <div className="bg-gray-800 rounded p-3">
          <div className="flex items-center gap-2 mb-1">
            <Zap className="w-4 h-4 text-yellow-400" />
            <span className="text-gray-400 text-sm">Active Sessions</span>
          </div>
          <div className="text-white font-bold text-xl">{stats.active_sessions}</div>
        </div>

        <div className="bg-gray-800 rounded p-3">
          <div className="flex items-center gap-2 mb-1">
            <TrendingUp className="w-4 h-4 text-red-400" />
            <span className="text-gray-400 text-sm">Attacks Detected</span>
          </div>
          <div className="text-white font-bold text-xl">{stats.total_attacks_detected}</div>
        </div>
      </div>

      {/* Storage Meter */}
      <div className="mb-4">
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-400 flex items-center gap-1">
            <Database className="w-4 h-4" /> Storage Used
          </span>
          <span className="text-white">{stats.storage_used_mb.toFixed(1)} MB</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div
            className="bg-cyan-500 h-2 rounded-full transition-all"
            style={{ width: `${storagePercentage}%` }}
          />
        </div>
      </div>

      {/* API Usage */}
      <div className="mb-4">
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-400">API Calls This Month</span>
          <span className="text-white">{stats.api_calls_this_month}</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <div
            className="bg-green-500 h-2 rounded-full transition-all"
            style={{ width: `${apiPercentage}%` }}
          />
        </div>
      </div>

      {/* Top Techniques */}
      <div>
        <div className="text-gray-400 text-sm mb-2">Top Techniques</div>
        <div className="space-y-1">
          {stats.top_techniques.map((tech, idx) => (
            <div key={idx} className="flex justify-between bg-gray-800 rounded p-2">
              <span className="text-white text-sm">{tech.technique_id}</span>
              <span className="text-cyan-400 text-sm">{tech.count}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default TenantStats;
