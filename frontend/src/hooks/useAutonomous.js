/**
 * PHANTOM MIND v5.0 - useAutonomous Hook
 * Custom hook for autonomous defense operations
 */

import { useState, useEffect, useCallback } from 'react';

export const useAutonomous = () => {
  const [rules, setRules] = useState([]);
  const [actions, setActions] = useState([]);
  const [whitelist, setWhitelist] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchRules = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/autonomous/rules');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setRules(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchActions = useCallback(async (sessionId = null) => {
    setLoading(true);
    try {
      const url = sessionId ? `/api/autonomous/actions?session_id=${sessionId}` : '/api/autonomous/actions';
      const response = await fetch(url);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setActions(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchWhitelist = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/autonomous/whitelist');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setWhitelist(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchStats = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/autonomous/stats');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setStats(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const executeAction = useCallback(async (actionId, autoApprove = false) => {
    try {
      const response = await fetch(`/api/autonomous/execute/${actionId}?auto_approve=${autoApprove}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    }
  }, []);

  const rollbackAction = useCallback(async (actionId) => {
    try {
      const response = await fetch(`/api/autonomous/rollback/${actionId}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    }
  }, []);

  const addWhitelistEntry = useCallback(async (entryType, value, reason) => {
    try {
      const response = await fetch('/api/autonomous/whitelist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ entry_type: entryType, value, reason })
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      fetchWhitelist();
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    }
  }, [fetchWhitelist]);

  return {
    rules,
    actions,
    whitelist,
    stats,
    loading,
    error,
    fetchRules,
    fetchActions,
    fetchWhitelist,
    fetchStats,
    executeAction,
    rollbackAction,
    addWhitelistEntry
  };
};
