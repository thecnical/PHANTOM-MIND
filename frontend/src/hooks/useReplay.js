/**
 * PHANTOM MIND v3.0 - useReplay Hook
 * Custom React hook for managing attack replay data
 */

import { useState, useEffect } from 'react';

export const useReplay = (attackerId, mockMode = false) => {
  const [sessions, setSessions] = useState([]);
  const [currentSession, setCurrentSession] = useState(null);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (attackerId) {
      fetchSessions();
    }
  }, [attackerId, mockMode]);

  const fetchSessions = async () => {
    setLoading(true);
    setError(null);
    
    try {
      if (mockMode) {
        // Mock data
        const mockSessions = [
          {
            replay_id: 'replay-1',
            attacker_id: attackerId,
            created_at: new Date().toISOString(),
            event_count: 5,
            duration_seconds: 300,
            phases: ['RECON', 'EXPLOIT']
          }
        ];
        setSessions(mockSessions);
      } else {
        const response = await fetch(`/api/replay/sessions/attacker/${attackerId}`);
        if (!response.ok) throw new Error('Failed to fetch replay sessions');
        const data = await response.json();
        setSessions(data);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching replay sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchSession = async (replayId) => {
    setLoading(true);
    setError(null);
    
    try {
      if (mockMode) {
        // Mock data
        const mockSession = {
          replay_id: replayId,
          attacker_id: attackerId,
          start_time: new Date().toISOString(),
          end_time: new Date().toISOString(),
          events: [
            {
              event_id: 'evt-1',
              timestamp: new Date().toISOString(),
              event_type: 'scan',
              action: 'Port scan',
              kill_chain_phase: 'RECON'
            }
          ],
          total_events: 1,
          duration_seconds: 60,
          summary: { phases: ['RECON'] }
        };
        setCurrentSession(mockSession);
        setEvents(mockSession.events);
      } else {
        const response = await fetch(`/api/replay/sessions/${replayId}`);
        if (!response.ok) throw new Error('Failed to fetch replay session');
        const data = await response.json();
        setCurrentSession(data);
        setEvents(data.events);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching replay session:', err);
    } finally {
      setLoading(false);
    }
  };

  const exportReplay = async (replayId, format = 'json') => {
    try {
      if (mockMode) {
        // Mock export
        const exportData = {
          replay_id: replayId,
          format: format,
          data: currentSession
        };
        return exportData;
      } else {
        const response = await fetch(`/api/replay/export/${replayId}?format=${format}`);
        if (!response.ok) throw new Error('Failed to export replay');
        const data = await response.json();
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error exporting replay:', err);
      return null;
    }
  };

  const createSession = async (sessionData) => {
    try {
      if (mockMode) {
        // Mock create
        const newSession = {
          ...sessionData,
          replay_id: `replay-${Date.now()}`
        };
        setSessions([...sessions, newSession]);
        return newSession;
      } else {
        const response = await fetch('/api/replay/sessions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(sessionData)
        });
        if (!response.ok) throw new Error('Failed to create replay session');
        const data = await response.json();
        setSessions([...sessions, data]);
        return data;
      }
    } catch (err) {
      setError(err.message);
      console.error('Error creating replay session:', err);
      return null;
    }
  };

  return {
    sessions,
    currentSession,
    events,
    loading,
    error,
    fetchSessions,
    fetchSession,
    exportReplay,
    createSession
  };
};
