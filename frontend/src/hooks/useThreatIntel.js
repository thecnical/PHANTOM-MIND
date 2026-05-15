/**
 * PHANTOM MIND v5.0 - useThreatIntel Hook
 * Custom hook for threat intelligence operations
 */

import { useState, useEffect, useCallback } from 'react';

export const useThreatIntel = () => {
  const [feed, setFeed] = useState(null);
  const [cves, setCves] = useState([]);
  const [threatActors, setThreatActors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchFeed = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/intel/feed');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setFeed(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchCVEs = useCallback(async (limit = 50) => {
    setLoading(true);
    try {
      const response = await fetch(`/api/intel/cves?limit=${limit}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setCves(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchThreatActors = useCallback(async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/intel/actors');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setThreatActors(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const correlateSession = useCallback(async (sessionId, detectedTechniques) => {
    setLoading(true);
    try {
      const response = await fetch(`/api/intel/correlate/${sessionId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ detectedTechniques })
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
  }, []);

  return {
    feed,
    cves,
    threatActors,
    loading,
    error,
    fetchFeed,
    fetchCVEs,
    fetchThreatActors,
    correlateSession
  };
};
