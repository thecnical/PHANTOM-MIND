/**
 * PHANTOM MIND v5.0 - useCompliance Hook
 * Custom hook for compliance reporting operations
 */

import { useState, useEffect, useCallback } from 'react';

export const useCompliance = (tenantId) => {
  const [reports, setReports] = useState([]);
  const [briefings, setBriefings] = useState([]);
  const [controls, setControls] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchReports = useCallback(async () => {
    if (!tenantId) return;
    setLoading(true);
    try {
      const response = await fetch(`/api/compliance/reports?tenant_id=${tenantId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setReports(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [tenantId]);

  const fetchBriefings = useCallback(async () => {
    if (!tenantId) return;
    setLoading(true);
    try {
      const response = await fetch(`/api/compliance/briefings?tenant_id=${tenantId}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setBriefings(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [tenantId]);

  const fetchControls = useCallback(async (framework = null, status = null) => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (framework) params.append('framework', framework);
      if (status) params.append('status', status);
      const url = `/api/compliance/controls${params.toString() ? '?' + params.toString() : ''}`;
      const response = await fetch(url);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setControls(data);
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
      const response = await fetch('/api/compliance/stats');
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

  const generateReport = useCallback(async (framework) => {
    if (!tenantId) return null;
    setLoading(true);
    try {
      const response = await fetch(`/api/compliance/reports?framework=${framework}&tenant_id=${tenantId}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      fetchReports();
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, [tenantId, fetchReports]);

  const generateBriefing = useCallback(async () => {
    if (!tenantId) return null;
    setLoading(true);
    try {
      const response = await fetch(`/api/compliance/briefings?tenant_id=${tenantId}`, {
        method: 'POST'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      fetchBriefings();
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, [tenantId, fetchBriefings]);

  const updateControlStatus = useCallback(async (controlId, framework, status, evidence, notes) => {
    try {
      const response = await fetch(`/api/compliance/controls/${controlId}?framework=${framework}&status=${status}&evidence=${JSON.stringify(evidence)}&notes=${notes}&tenant_id=${tenantId}&performed_by=user`, {
        method: 'PUT'
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      fetchControls(framework);
      setError(null);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    }
  }, [tenantId, fetchControls]);

  return {
    reports,
    briefings,
    controls,
    stats,
    loading,
    error,
    fetchReports,
    fetchBriefings,
    fetchControls,
    fetchStats,
    generateReport,
    generateBriefing,
    updateControlStatus
  };
};
