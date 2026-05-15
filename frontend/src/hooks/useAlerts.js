/**
 * PHANTOM MIND v2.0 - useAlerts Hook
 * Custom React hook for alert management
 */

import { useState, useEffect, useCallback } from 'react';
import { apiService } from '../services/api.service';
import { mockDataService } from '../services/mockdata.service';

export function useAlerts(useMock = false) {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAlerts = useCallback(async () => {
    setLoading(true);
    try {
      const data = useMock ? mockDataService.getAlerts() : await apiService.getAlerts();
      setAlerts(data.alerts || data);
      setError(null);
    } catch (err) {
      setError(err);
      if (useMock) {
        setAlerts(mockDataService.getAlerts());
      }
    } finally {
      setLoading(false);
    }
  }, [useMock]);

  const acknowledgeAlert = useCallback(async (alertId) => {
    try {
      await apiService.acknowledgeAlert(alertId);
      setAlerts(prev => prev.map(alert => 
        alert.id === alertId || alert.timestamp === alertId
          ? { ...alert, acknowledged: true, acknowledged_at: new Date().toISOString() }
          : alert
      ));
    } catch (err) {
      setError(err);
    }
  }, []);

  const addAlert = useCallback((alert) => {
    setAlerts(prev => [alert, ...prev].slice(0, 100));
  }, []);

  useEffect(() => {
    fetchAlerts();
  }, [fetchAlerts]);

  return {
    alerts,
    loading,
    error,
    fetchAlerts,
    acknowledgeAlert,
    addAlert,
  };
}
