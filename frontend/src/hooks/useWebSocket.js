/**
 * PHANTOM MIND v2.0 - useWebSocket Hook
 * Custom React hook for WebSocket connection management
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { wsService } from '../services/websocket.service';

export function useWebSocket(path = '/ws/dashboard') {
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState(null);
  const reconnectTimeoutRef = useRef(null);

  const connect = useCallback(async () => {
    try {
      await wsService.connect(path);
    } catch (err) {
      setError(err);
    }
  }, [path]);

  const disconnect = useCallback(() => {
    wsService.disconnect();
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
  }, []);

  const sendMessage = useCallback((data) => {
    wsService.send(data);
  }, []);

  const on = useCallback((event, callback) => {
    wsService.on(event, callback);
  }, []);

  const off = useCallback((event, callback) => {
    wsService.off(event, callback);
  }, []);

  useEffect(() => {
    const handleConnected = (isConnected) => {
      setConnected(isConnected);
      if (!isConnected) {
        setError(new Error('WebSocket disconnected'));
      } else {
        setError(null);
      }
    };

    const handleError = (err) => {
      setError(err);
    };

    wsService.on('connected', handleConnected);
    wsService.on('error', handleError);

    connect();

    return () => {
      wsService.off('connected', handleConnected);
      wsService.off('error', handleError);
      disconnect();
    };
  }, [connect, disconnect]);

  return {
    connected,
    error,
    connect,
    disconnect,
    sendMessage,
    on,
    off,
    isConnected: () => wsService.isConnected(),
  };
}
