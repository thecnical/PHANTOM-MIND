/**
 * PHANTOM MIND v4.0 - useMitre Hook
 * Custom React hook for MITRE ATT&CK data
 */

import { useState, useEffect, useCallback } from 'react';

export const useMitre = (sessionId = null) => {
  const [tactics, setTactics] = useState([]);
  const [coverage, setCoverage] = useState(null);
  const [mitigations, setMitigations] = useState([]);
  const [techniques, setTechniques] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchTactics = useCallback(async (sid) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/mitre/session/${sid}`);
      if (!response.ok) throw new Error('Failed to fetch tactics');
      const data = await response.json();
      setTactics(data.tactics_in_order || []);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching tactics:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchCoverage = useCallback(async (sid) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/mitre/coverage/${sid}`);
      if (!response.ok) throw new Error('Failed to fetch coverage');
      const data = await response.json();
      setCoverage(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching coverage:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchMitigations = useCallback(async (sid) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/mitre/mitigations/${sid}`);
      if (!response.ok) throw new Error('Failed to fetch mitigations');
      const data = await response.json();
      setMitigations(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching mitigations:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchTechniques = useCallback(async (filters = {}) => {
    setLoading(true);
    setError(null);
    
    try {
      let url = '/api/mitre/techniques';
      const params = new URLSearchParams();
      if (filters.session_id) params.append('session_id', filters.session_id);
      if (filters.tactic) params.append('tactic', filters.tactic);
      if (params.toString()) url += `?${params.toString()}`;

      const response = await fetch(url);
      if (!response.ok) throw new Error('Failed to fetch techniques');
      const data = await response.json();
      setTechniques(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching techniques:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const downloadNavigatorLayer = useCallback(async (sid) => {
    try {
      const response = await fetch(`/api/mitre/navigator/${sid}`);
      if (!response.ok) throw new Error('Failed to download navigator layer');
      
      const data = await response.json();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `mitre_navigator_${sid}.json`;
      a.click();
      URL.revokeObjectURL(url);
      
      return true;
    } catch (err) {
      setError(err.message);
      console.error('Error downloading navigator layer:', err);
      return false;
    }
  }, []);

  return {
    tactics,
    coverage,
    mitigations,
    techniques,
    loading,
    error,
    fetchTactics,
    fetchCoverage,
    fetchMitigations,
    fetchTechniques,
    downloadNavigatorLayer
  };
};
