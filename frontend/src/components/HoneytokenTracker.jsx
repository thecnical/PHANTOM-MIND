/**
 * PHANTOM MIND v3.0 - Honeytoken Tracker
 * Grid of all active honeytokens
 * Status: planted / accessed / triggered
 * When triggered: red flash + alert sound
 * Shows what attacker did with the token
 * Timeline of all honeytoken interactions
 */

import React, { useState, useEffect } from 'react';
import { Shield, AlertTriangle, Clock, Eye, Zap } from 'lucide-react';

const HoneytokenTracker = ({ mockMode = false }) => {
  const [honeytokens, setHoneytokens] = useState([]);
  const [events, setEvents] = useState([]);
  const [filterStatus, setFilterStatus] = useState('all');
  const [triggeredToken, setTriggeredToken] = useState(null);

  // Mock data for development
  const mockHoneytokens = [
    {
      token_id: 'token-1',
      token_type: 'credential',
      status: 'triggered',
      service: 'SSH',
      username: 'admin',
      location: '/etc/ssh/credentials',
      created_at: '2024-01-01T10:00:00',
      triggered_at: '2024-01-01T10:05:00',
      attacker_id: 'attacker-1'
    },
    {
      token_id: 'token-2',
      token_type: 'document',
      status: 'accessed',
      filename: 'financial_report.pdf',
      location: '/documents/financial',
      created_at: '2024-01-01T11:00:00',
      accessed_at: '2024-01-01T11:30:00',
      attacker_id: 'attacker-2'
    },
    {
      token_id: 'token-3',
      token_type: 'database',
      status: 'planted',
      schema_type: 'user_accounts',
      location: '/database/dumps',
      created_at: '2024-01-01T12:00:00',
      attacker_id: null
    },
    {
      token_id: 'token-4',
      token_type: 'credential',
      status: 'planted',
      service: 'RDP',
      username: 'user1',
      location: '/windows/credentials',
      created_at: '2024-01-01T13:00:00',
      attacker_id: null
    },
  ];

  const mockEvents = [
    {
      event_id: 'evt-1',
      token_id: 'token-1',
      timestamp: '2024-01-01T10:05:00',
      source_ip: '192.168.1.100',
      user_agent: 'OpenSSH_8.0',
      action_taken: 'ssh_login_attempt',
      event_type: 'trigger'
    },
    {
      event_id: 'evt-2',
      token_id: 'token-2',
      timestamp: '2024-01-01T11:30:00',
      source_ip: '10.0.0.50',
      user_agent: 'Mozilla/5.0',
      action_taken: 'document_download',
      event_type: 'access'
    },
  ];

  useEffect(() => {
    if (mockMode) {
      setHoneytokens(mockHoneytokens);
      setEvents(mockEvents);
    } else {
      fetchHoneytokens();
      const interval = setInterval(fetchHoneytokens, 10000);
      return () => clearInterval(interval);
    }
  }, [mockMode, filterStatus]);

  const fetchHoneytokens = () => {
    if (!mockMode) {
      let url = '/api/honeytokens/';
      if (filterStatus !== 'all') {
        url += `?status=${filterStatus}`;
      }

      fetch(url)
        .then(res => res.json())
        .then(data => {
          setHoneytokens(data);
          // Check for newly triggered tokens
          const newlyTriggered = data.filter(t => t.status === 'triggered' && !triggeredToken);
          if (newlyTriggered.length > 0) {
            setTriggeredToken(newlyTriggered[0].token_id);
            // Play alert sound
            playAlertSound();
            setTimeout(() => setTriggeredToken(null), 3000);
          }
        })
        .catch(err => console.error('Error fetching honeytokens:', err));

      fetch('/api/honeytokens/events/')
        .then(res => res.json())
        .then(data => setEvents(data))
        .catch(err => console.error('Error fetching events:', err));
    }
  };

  const playAlertSound = () => {
    const audio = new Audio('/alert.mp3');
    audio.play().catch(err => console.error('Audio play failed:', err));
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'triggered':
        return 'border-red-500 bg-red-500/10';
      case 'accessed':
        return 'border-yellow-500 bg-yellow-500/10';
      case 'planted':
        return 'border-green-500 bg-green-500/10';
      default:
        return 'border-gray-500 bg-gray-500/10';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'triggered':
        return <AlertTriangle className="w-4 h-4 text-red-400" />;
      case 'accessed':
        return <Eye className="w-4 h-4 text-yellow-400" />;
      case 'planted':
        return <Shield className="w-4 h-4 text-green-400" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'credential':
        return <Shield className="w-4 h-4 text-cyan-400" />;
      case 'document':
        return <Clock className="w-4 h-4 text-cyan-400" />;
      case 'database':
        return <Zap className="w-4 h-4 text-cyan-400" />;
      default:
        return <Shield className="w-4 h-4 text-cyan-400" />;
    }
  };

  const getTokenEvents = (tokenId) => {
    return events.filter(e => e.token_id === tokenId);
  };

  const filteredTokens = honeytokens.filter(
    token => filterStatus === 'all' || token.status === filterStatus
  );

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Shield className="w-5 h-5" />
          Honeytoken Tracker
        </h3>
        <div className="flex gap-2">
          {['all', 'planted', 'accessed', 'triggered'].map(status => (
            <button
              key={status}
              onClick={() => setFilterStatus(status)}
              className={`px-3 py-1 rounded text-sm capitalize ${
                filterStatus === status
                  ? 'bg-cyan-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              {status}
            </button>
          ))}
        </div>
      </div>

      {/* Honeytoken Grid */}
      <div className="grid grid-cols-2 gap-3 mb-4">
        {filteredTokens.map((token) => (
          <div
            key={token.token_id}
            className={`border-2 rounded-lg p-3 transition-all ${getStatusColor(token.status)} ${triggeredToken === token.token_id ? 'animate-pulse' : ''}`}
          >
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                {getTypeIcon(token.token_type)}
                <span className="text-white font-bold text-sm capitalize">{token.token_type}</span>
              </div>
              {getStatusIcon(token.status)}
            </div>
            
            <div className="text-gray-300 text-xs mb-1">
              {token.service && `Service: ${token.service}`}
              {token.filename && `File: ${token.filename}`}
              {token.schema_type && `Schema: ${token.schema_type}`}
            </div>
            
            <div className="text-gray-400 text-xs mb-1">Location: {token.location}</div>
            
            {token.attacker_id && (
              <div className="text-red-400 text-xs">
                Attacker: {token.attacker_id}
              </div>
            )}
            
            <div className="text-gray-500 text-xs mt-2">
              Created: {new Date(token.created_at).toLocaleString()}
            </div>
            
            {token.status === 'triggered' && (
              <div className="text-red-400 text-xs font-bold mt-1">
                Triggered: {new Date(token.triggered_at).toLocaleString()}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Events Timeline */}
      <div className="bg-gray-800 rounded-lg p-3">
        <h4 className="text-white font-bold text-sm mb-3 flex items-center gap-2">
          <Clock className="w-4 h-4" />
          Recent Events
        </h4>
        <div className="space-y-2 max-h-40 overflow-y-auto">
          {events.length === 0 ? (
            <div className="text-gray-400 text-center py-4 text-sm">No events yet</div>
          ) : (
            events.map((event) => (
              <div
                key={event.event_id}
                className={`bg-gray-700 rounded p-2 text-xs ${
                  event.event_type === 'trigger' ? 'border-l-4 border-red-500' : 'border-l-4 border-yellow-500'
                }`}
              >
                <div className="flex justify-between items-center mb-1">
                  <span className="text-white font-bold">{event.token_id}</span>
                  <span className="text-gray-400">{new Date(event.timestamp).toLocaleString()}</span>
                </div>
                <div className="text-gray-300">
                  {event.source_ip} - {event.action_taken}
                </div>
                <div className="text-gray-500">{event.user_agent}</div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="mt-4 grid grid-cols-4 gap-2 text-center text-sm">
        <div className="bg-gray-800 rounded p-2">
          <div className="text-cyan-400 font-bold">{honeytokens.length}</div>
          <div className="text-gray-400 text-xs">Total</div>
        </div>
        <div className="bg-gray-800 rounded p-2">
          <div className="text-green-400 font-bold">
            {honeytokens.filter(t => t.status === 'planted').length}
          </div>
          <div className="text-gray-400 text-xs">Planted</div>
        </div>
        <div className="bg-gray-800 rounded p-2">
          <div className="text-yellow-400 font-bold">
            {honeytokens.filter(t => t.status === 'accessed').length}
          </div>
          <div className="text-gray-400 text-xs">Accessed</div>
        </div>
        <div className="bg-gray-800 rounded p-2">
          <div className="text-red-400 font-bold">
            {honeytokens.filter(t => t.status === 'triggered').length}
          </div>
          <div className="text-gray-400 text-xs">Triggered</div>
        </div>
      </div>
    </div>
  );
};

export default HoneytokenTracker;
