/**
 * PHANTOM MIND v5.0 - useAssistant Hook
 * Custom hook for AI assistant operations
 */

import { useState, useEffect, useCallback } from 'react';

export const useAssistant = (tenantId) => {
  const [sessions, setSessions] = useState([]);
  const [currentSession, setCurrentSession] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSessions = useCallback(async () => {
    if (!tenantId) return;
    setLoading(true);
    try {
      const response = await fetch(`/api/assistant/sessions?tenant_id=${tenantId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setSessions(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [tenantId]);

  const fetchSession = useCallback(async (sessionId) => {
    setLoading(true);
    try {
      const response = await fetch(`/api/assistant/sessions/${sessionId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setCurrentSession(data);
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
      const response = await fetch('/api/assistant/stats');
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

  const sendMessage = useCallback(async (assistantType, message, sessionId = null) => {
    if (!tenantId) return null;
    setLoading(true);
    try {
      const response = await fetch('/api/assistant/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          assistant_type: assistantType,
          message,
          tenant_id: tenantId,
          session_id: sessionId
        })
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      if (!sessionId) {
        setCurrentSession(data);
        fetchSessions();
      } else {
        fetchSession(sessionId);
      }
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, [tenantId, fetchSessions, fetchSession]);

  const generateAttackPlan = useCallback(async (sessionId, target, objectives) => {
    if (!tenantId) return null;
    setLoading(true);
    try {
      const response = await fetch(`/api/assistant/attack-plan?session_id=${sessionId}&target=${encodeURIComponent(target)}&objectives=${JSON.stringify(objectives)}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, [tenantId]);

  const generateDefenseRecommendation = useCallback(async (sessionId, threatDescription) => {
    if (!tenantId) return null;
    setLoading(true);
    try {
      const response = await fetch(`/api/assistant/defense-recommendation?session_id=${sessionId}&threat_description=${encodeURIComponent(threatDescription)}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, [tenantId]);

  return {
    sessions,
    currentSession,
    stats,
    loading,
    error,
    fetchSessions,
    fetchSession,
    fetchStats,
    sendMessage,
    generateAttackPlan,
    generateDefenseRecommendation
  };
};
