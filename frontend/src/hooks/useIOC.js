/**
 * PHANTOM MIND v3.0 - useIOC Hook
 * Custom React hook for managing IOC (Indicator of Compromise) data
 */

import { useState, useEffect, useCallback } from 'react';

export const useIOC = (mockMode = false) => {
  const [iocs, setIOCs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState({ startDate: null, endDate: null });

  useEffect(() => {
    fetchIOCs();
  }, [mockMode, filter]);

  const fetchIOCs = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      let url = '/api/ioc/';
      const params = new URLSearchParams();
      if (filter.startDate) params.append('start_date', filter.startDate);
      if (filter.endDate) params.append('end_date', filter.endDate);
      if (params.toString()) url += `?${params.toString()}`;

      if (mockMode) {
        // Mock data
        const mockIOCs = [
          {
            id: 'indicator--1',
            type: 'indicator',
            pattern: "[network-traffic:src_ref.value = '192.168.1.100']",
            ip_address: '192.168.1.100',
            user_agent: 'nmap/7.80',
            tool_guess: 'nmap',
            threat_score: 0.8,
            kill_chain_phase: 'RECON',
            created: new Date().toISOString()
          },
          {
            id: 'indicator--2',
            type: 'indicator',
            pattern: "[network-traffic:src_ref.value = '10.0.0.50']",
            ip_address: '10.0.0.50',
            user_agent: 'masscan/1.3.2',
            tool_guess: 'masscan',
            threat_score: 0.9,
            kill_chain_phase: 'EXPLOIT',
            created: new Date().toISOString()
          }
        ];
        setIOCs(mockIOCs);
      } else {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to fetch IOCs');
        const data = await response.json();
        setIOCs(data);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching IOCs:', err);
    } finally {
      setLoading(false);
    }
  }, [mockMode, filter]);

  const fetchIOC = async (iocId) => {
    try {
      if (mockMode) {
        return iocs.find(i => i.id === iocId) || null;
      } else {
        const response = await fetch(`/api/ioc/${iocId}`);
        if (!response.ok) throw new Error('Failed to fetch IOC');
        const data = await response.json();
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching IOC:', err);
      return null;
    }
  };

  const fetchIOCsByAttacker = async (attackerId) => {
    try {
      if (mockMode) {
        return iocs.filter(i => i.attacker_id === attackerId);
      } else {
        const response = await fetch(`/api/ioc/attacker/${attackerId}`);
        if (!response.ok) throw new Error('Failed to fetch IOCs by attacker');
        const data = await response.json();
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching IOCs by attacker:', err);
      return [];
    }
  };

  const createIOC = async (iocData) => {
    try {
      if (mockMode) {
        const newIOC = {
          ...iocData,
          id: `indicator--${Date.now()}`,
          created: new Date().toISOString(),
          modified: new Date().toISOString()
        };
        setIOCs([...iocs, newIOC]);
        return newIOC;
      } else {
        const response = await fetch('/api/ioc/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(iocData)
        });
        if (!response.ok) throw new Error('Failed to create IOC');
        const data = await response.json();
        setIOCs([...iocs, data]);
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error creating IOC:', err);
      return null;
    }
  };

  const deleteIOC = async (iocId) => {
    try {
      if (mockMode) {
        setIOCs(iocs.filter(i => i.id !== iocId));
        return true;
      } else {
        const response = await fetch(`/api/ioc/${iocId}`, {
          method: 'DELETE'
        });
        if (!response.ok) throw new Error('Failed to delete IOC');
        setIOCs(iocs.filter(i => i.id !== iocId));
        return true;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error deleting IOC:', err);
      return false;
    }
  };

  const exportIOCs = async (format = 'stix') => {
    try {
      let url = '/api/ioc/export/stix';
      const params = new URLSearchParams();
      if (filter.startDate) params.append('start_date', filter.startDate);
      if (filter.endDate) params.append('end_date', filter.endDate);
      if (params.toString()) url += `?${params.toString()}`;

      if (mockMode) {
        const exportData = {
          type: 'bundle',
          id: `bundle--${Date.now()}`,
          objects: iocs
        };
        return exportData;
      } else {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to export IOCs');
        const data = await response.json();
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error exporting IOCs:', err);
      return null;
    }
  };

  const copyIOC = (ioc) => {
    const text = `${ioc.ip_address} - ${ioc.tool_guess} - ${ioc.kill_chain_phase} - Threat: ${(ioc.threat_score * 100).toFixed(0)}%`;
    navigator.clipboard.writeText(text);
  };

  const updateFilter = (newFilter) => {
    setFilter({ ...filter, ...newFilter });
  };

  return {
    iocs,
    loading,
    error,
    filter,
    fetchIOCs,
    fetchIOC,
    fetchIOCsByAttacker,
    createIOC,
    deleteIOC,
    exportIOCs,
    copyIOC,
    updateFilter
  };
};
