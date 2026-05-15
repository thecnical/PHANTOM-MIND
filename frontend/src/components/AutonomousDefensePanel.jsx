/**
 * PHANTOM MIND v5.0 - Autonomous Defense Panel
 * Zero-touch defensive operations with approval workflow
 */

import React, { useState, useEffect } from 'react';
import { Shield, CheckCircle, XCircle, AlertTriangle, Lock } from 'lucide-react';

const AutonomousDefensePanel = () => {
  const [rules, setRules] = useState([]);
  const [actions, setActions] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [rulesRes, actionsRes, statsRes] = await Promise.all([
        fetch('/api/autonomous/rules'),
        fetch('/api/autonomous/actions'),
        fetch('/api/autonomous/stats')
      ]);

      if (!rulesRes.ok || !actionsRes.ok || !statsRes.ok) {
        throw new Error('HTTP error');
      }

      const [rulesData, actionsData, statsData] = await Promise.all([
        rulesRes.json(),
        actionsRes.json(),
        statsRes.json()
      ]);

      setRules(rulesData);
      setActions(actionsData);
      setStats(statsData);
    } catch (err) {
      console.error('Error fetching defense data:', err);
      setError(err.message);
    } finally {
      setLoading(false);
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
          <Shield className="w-5 h-5" />
          Autonomous Defense
        </h3>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-4 gap-2 mb-4">
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-green-400 font-bold">{stats.successful_actions}</div>
            <div className="text-gray-400 text-xs">Successful</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-red-400 font-bold">{stats.failed_actions}</div>
            <div className="text-gray-400 text-xs">Failed</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-cyan-400 font-bold">{stats.blocked_ips}</div>
            <div className="text-gray-400 text-xs">IPs Blocked</div>
          </div>
          <div className="bg-gray-800 rounded p-2 text-center">
            <div className="text-yellow-400 font-bold">{stats.isolated_hosts}</div>
            <div className="text-gray-400 text-xs">Hosts Isolated</div>
          </div>
        </div>
      )}

      {/* Rules */}
      <div className="mb-4">
        <h4 className="text-white font-bold text-sm mb-2">Defense Rules</h4>
        <div className="space-y-2">
          {rules.slice(0, 3).map((rule) => (
            <div key={rule.rule_id} className="bg-gray-800 rounded p-2">
              <div className="flex justify-between items-center">
                <div className="text-white font-bold text-sm">{rule.name}</div>
                <div className="flex items-center gap-2">
                  {rule.auto_approve ? (
                    <Lock className="w-3 h-3 text-cyan-400" title="Auto-approved" />
                  ) : null}
                  <div className={`text-xs px-2 py-1 rounded ${
                    rule.enabled ? 'bg-green-600 text-white' : 'bg-gray-600 text-white'
                  }`}>
                    {rule.enabled ? 'Active' : 'Disabled'}
                  </div>
                </div>
              </div>
              <div className="text-gray-400 text-xs">{rule.action_type}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Actions */}
      <div>
        <h4 className="text-white font-bold text-sm mb-2">Recent Actions</h4>
        <div className="space-y-2">
          {actions.slice(0, 3).map((action) => (
            <div key={action.action_id} className="bg-gray-800 rounded p-2">
              <div className="flex justify-between items-center">
                <div className="text-white font-bold text-sm">{action.action_type}</div>
                <div className={`text-xs flex items-center gap-1 ${
                  action.status === 'completed' ? 'text-green-400' :
                  action.status === 'failed' ? 'text-red-400' :
                  'text-yellow-400'
                }`}>
                  {action.status === 'completed' && <CheckCircle className="w-3 h-3" />}
                  {action.status === 'failed' && <XCircle className="w-3 h-3" />}
                  {action.status === 'pending' && <AlertTriangle className="w-3 h-3" />}
                  {action.status}
                </div>
              </div>
              <div className="text-gray-400 text-xs">{action.target}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AutonomousDefensePanel;
