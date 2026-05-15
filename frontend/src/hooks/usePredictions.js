/**
 * PHANTOM MIND v2.0 - usePredictions Hook
 * Custom React hook for prediction data management
 */

import { useState, useEffect, useCallback } from 'react';
import { apiService } from '../services/api.service';
import { mockDataService } from '../services/mockdata.service';

export function usePredictions(useMock = false) {
  const [predictions, setPredictions] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchPredictions = useCallback(async () => {
    setLoading(true);
    try {
      const data = useMock ? mockDataService.getPredictions() : await apiService.getPredictions();
      setPredictions(data.predictions || data);
      setError(null);
    } catch (err) {
      setError(err);
      if (useMock) {
        setPredictions(mockDataService.getPredictions());
      }
    } finally {
      setLoading(false);
    }
  }, [useMock]);

  const getAttackerPredictions = useCallback(async (attackerId) => {
    try {
      const data = useMock 
        ? mockDataService.getPredictions()[attackerId]
        : await apiService.getAttackerPredictions(attackerId);
      return data;
    } catch (err) {
      setError(err);
      return null;
    }
  }, [useMock]);

  const updatePrediction = useCallback((attackerId, prediction) => {
    setPredictions(prev => ({
      ...prev,
      [attackerId]: prediction
    }));
  }, []);

  useEffect(() => {
    fetchPredictions();
  }, [fetchPredictions]);

  return {
    predictions,
    loading,
    error,
    fetchPredictions,
    getAttackerPredictions,
    updatePrediction,
  };
}
