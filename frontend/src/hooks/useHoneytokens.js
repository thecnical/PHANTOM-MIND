/**
 * PHANTOM MIND v3.0 - useHoneytokens Hook
 * Custom React hook for managing honeytoken data
 */

import { useState, useEffect, useCallback } from 'react';

export const useHoneytokens = (mockMode = false) => {
  const [honeytokens, setHoneytokens] = useState([]);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState({ status: null, type: null });

  useEffect(() => {
    fetchHoneytokens();
    const interval = setInterval(fetchHoneytokens, 10000);
    return () => clearInterval(interval);
  }, [mockMode, filter]);

  const fetchHoneytokens = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      let url = '/api/honeytokens/';
      const params = new URLSearchParams();
      if (filter.status) params.append('status', filter.status);
      if (filter.type) params.append('token_type', filter.type);
      if (params.toString()) url += `?${params.toString()}`;

      if (mockMode) {
        // Mock data
        const mockTokens = [
          {
            token_id: 'token-1',
            token_type: 'credential',
            status: 'planted',
            service: 'SSH',
            username: 'admin',
            location: '/etc/ssh/credentials',
            created_at: new Date().toISOString()
          },
          {
            token_id: 'token-2',
            token_type: 'document',
            status: 'accessed',
            filename: 'financial_report.pdf',
            location: '/documents/financial',
            created_at: new Date().toISOString(),
            accessed_at: new Date().toISOString()
          }
        ];
        setHoneytokens(mockTokens);
      } else {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to fetch honeytokens');
        const data = await response.json();
        setHoneytokens(data);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching honeytokens:', err);
    } finally {
      setLoading(false);
    }
  }, [mockMode, filter]);

  const fetchEvents = useCallback(async () => {
    try {
      if (mockMode) {
        const mockEvents = [
          {
            event_id: 'evt-1',
            token_id: 'token-2',
            timestamp: new Date().toISOString(),
            source_ip: '192.168.1.100',
            user_agent: 'Mozilla/5.0',
            action_taken: 'document_download',
            event_type: 'access'
          }
        ];
        setEvents(mockEvents);
      } else {
        const response = await fetch('/api/honeytokens/events/');
        if (!response.ok) throw new Error('Failed to fetch honeytoken events');
        const data = await response.json();
        setEvents(data);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching honeytoken events:', err);
    }
  }, [mockMode]);

  const createHoneytoken = async (tokenData) => {
    try {
      if (mockMode) {
        const newToken = {
          ...tokenData,
          token_id: `token-${Date.now()}`,
          status: 'planted',
          created_at: new Date().toISOString(),
          planted_at: new Date().toISOString()
        };
        setHoneytokens([...honeytokens, newToken]);
        return newToken;
      } else {
        const response = await fetch('/api/honeytokens/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(tokenData)
        });
        if (!response.ok) throw new Error('Failed to create honeytoken');
        const data = await response.json();
        setHoneytokens([...honeytokens, data]);
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error creating honeytoken:', err);
      return null;
    }
  };

  const markAccessed = async (tokenId, attackerId, sourceIp, userAgent) => {
    try {
      if (mockMode) {
        const updatedTokens = honeytokens.map(t =>
          t.token_id === tokenId ? { ...t, status: 'accessed', accessed_at: new Date().toISOString(), attacker_id } : t
        );
        setHoneytokens(updatedTokens);
        return updatedTokens.find(t => t.token_id === tokenId);
      } else {
        const response = await fetch(`/api/honeytokens/${tokenId}/access`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ attacker_id: attackerId, source_ip: sourceIp, user_agent: userAgent })
        });
        if (!response.ok) throw new Error('Failed to mark honeytoken as accessed');
        const data = await response.json();
        setHoneytokens(honeytokens.map(t => t.token_id === tokenId ? data : t));
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error marking honeytoken as accessed:', err);
      return null;
    }
  };

  const markTriggered = async (tokenId, actionTaken) => {
    try {
      if (mockMode) {
        const updatedTokens = honeytokens.map(t =>
          t.token_id === tokenId ? { ...t, status: 'triggered', triggered_at: new Date().toISOString() } : t
        );
        setHoneytokens(updatedTokens);
        // Add event
        const newEvent = {
          event_id: `evt-${Date.now()}`,
          token_id: tokenId,
          timestamp: new Date().toISOString(),
          source_ip: 'unknown',
          user_agent: 'unknown',
          action_taken: actionTaken,
          event_type: 'trigger'
        };
        setEvents([...events, newEvent]);
        return updatedTokens.find(t => t.token_id === tokenId);
      } else {
        const response = await fetch(`/api/honeytokens/${tokenId}/trigger`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ action_taken })
        });
        if (!response.ok) throw new Error('Failed to mark honeytoken as triggered');
        const data = await response.json();
        setHoneytokens(honeytokens.map(t => t.token_id === tokenId ? data : t));
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error marking honeytoken as triggered:', err);
      return null;
    }
  };

  const deleteHoneytoken = async (tokenId) => {
    try {
      if (mockMode) {
        setHoneytokens(honeytokens.filter(t => t.token_id !== tokenId));
        return true;
      } else {
        const response = await fetch(`/api/honeytokens/${tokenId}`, {
          method: 'DELETE'
        });
        if (!response.ok) throw new Error('Failed to delete honeytoken');
        setHoneytokens(honeytokens.filter(t => t.token_id !== tokenId));
        return true;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error deleting honeytoken:', err);
      return false;
    }
  };

  const updateFilter = (newFilter) => {
    setFilter({ ...filter, ...newFilter });
  };

  return {
    honeytokens,
    events,
    loading,
    error,
    filter,
    fetchHoneytokens,
    fetchEvents,
    createHoneytoken,
    markAccessed,
    markTriggered,
    deleteHoneytoken,
    updateFilter
  };
};
