/**
 * PHANTOM MIND v2.0 - useAttackers Hook
 * Custom React hook for attacker data management
 */

import { useState, useEffect, useCallback } from 'react';
import { apiService } from '../services/api.service';
import { mockDataService } from '../services/mockdata.service';

export function useAttackers(useMock = false) {
  const [attackers, setAttackers] = useState([]);
  const [profiles, setProfiles] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAttackers = useCallback(async () => {
    setLoading(true);
    try {
      const data = useMock ? mockDataService.getAttackers() : await apiService.getAttackers();
      setAttackers(data.attackers || data);
      setError(null);
    } catch (err) {
      setError(err);
      if (useMock) {
        setAttackers(mockDataService.getAttackers());
      }
    } finally {
      setLoading(false);
    }
  }, [useMock]);

  const fetchProfiles = useCallback(async () => {
    try {
      const data = useMock ? mockDataService.getProfiles() : await apiService.getDashboard();
      setProfiles(data.profiles || data);
    } catch (err) {
      setError(err);
      if (useMock) {
        setProfiles(mockDataService.getProfiles());
      }
    }
  }, [useMock]);

  const getAttacker = useCallback(async (attackerId) => {
    try {
      const data = useMock 
        ? mockDataService.getAttackers().find(a => a.attacker_id === attackerId)
        : await apiService.getAttacker(attackerId);
      return data;
    } catch (err) {
      setError(err);
      return null;
    }
  }, [useMock]);

  const resetAttacker = useCallback(async (attackerId) => {
    try {
      await apiService.resetAttacker(attackerId);
      await fetchAttackers();
    } catch (err) {
      setError(err);
    }
  }, [fetchAttackers]);

  useEffect(() => {
    fetchAttackers();
    fetchProfiles();
  }, [fetchAttackers, fetchProfiles]);

  return {
    attackers,
    profiles,
    loading,
    error,
    fetchAttackers,
    fetchProfiles,
    getAttacker,
    resetAttacker,
  };
}
