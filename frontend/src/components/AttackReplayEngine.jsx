/**
 * PHANTOM MIND v3.0 - Attack Replay Engine
 * Records every attacker action with timestamp
 * Play/pause/rewind controls (like a video player)
 * Timeline scrubber showing kill chain phases
 * Speed control: 0.5x, 1x, 2x, 5x, 10x
 * Export replay as JSON report
 */

import React, { useState, useEffect, useRef } from 'react';
import { Play, Pause, SkipBack, SkipForward, Download, Clock } from 'lucide-react';

const AttackReplayEngine = ({ attackerId, mockMode = false }) => {
  const [events, setEvents] = useState([]);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [killChainPhases, setKillChainPhases] = useState([]);
  const [duration, setDuration] = useState(0);
  const intervalRef = useRef(null);

  // Mock data for development
  const mockEvents = [
    { event_id: '1', timestamp: '2024-01-01T10:00:00', event_type: 'scan', action: 'Port scan detected', kill_chain_phase: 'RECON' },
    { event_id: '2', timestamp: '2024-01-01T10:01:00', event_type: 'probe', action: 'Service probe', kill_chain_phase: 'RECON' },
    { event_id: '3', timestamp: '2024-01-01T10:05:00', event_type: 'exploit', action: 'Exploit attempt', kill_chain_phase: 'EXPLOIT' },
    { event_id: '4', timestamp: '2024-01-01T10:10:00', event_type: 'install', action: 'Backdoor installed', kill_chain_phase: 'INSTALL' },
    { event_id: '5', timestamp: '2024-01-01T10:15:00', event_type: 'c2', action: 'C2 connection established', kill_chain_phase: 'C2' },
  ];

  useEffect(() => {
    if (mockMode) {
      setEvents(mockEvents);
      setKillChainPhases(['RECON', 'EXPLOIT', 'INSTALL', 'C2']);
      setDuration(mockEvents.length);
    } else {
      // Fetch real data from API
      fetch(`/api/replay/sessions/attacker/${attackerId}`)
        .then(res => res.json())
        .then(data => {
          if (data.length > 0) {
            fetch(`/api/replay/sessions/${data[0].replay_id}`)
              .then(res => res.json())
              .then(session => {
                setEvents(session.events);
                setKillChainPhases(session.summary.phases || []);
                setDuration(session.total_events);
              });
          }
        })
        .catch(err => console.error('Error fetching replay data:', err));
    }
  }, [attackerId, mockMode]);

  useEffect(() => {
    if (isPlaying && currentIndex < events.length - 1) {
      intervalRef.current = setInterval(() => {
        setCurrentIndex(prev => Math.min(prev + 1, events.length - 1));
      }, 1000 / playbackSpeed);
    } else {
      clearInterval(intervalRef.current);
    }

    return () => clearInterval(intervalRef.current);
  }, [isPlaying, currentIndex, events.length, playbackSpeed]);

  const handlePlayPause = () => {
    setIsPlaying(!isPlaying);
  };

  const handleSkipBack = () => {
    setCurrentIndex(Math.max(0, currentIndex - 1));
  };

  const handleSkipForward = () => {
    setCurrentIndex(Math.min(events.length - 1, currentIndex + 1));
  };

  const handleSeek = (e) => {
    const newIndex = parseInt(e.target.value);
    setCurrentIndex(newIndex);
  };

  const handleSpeedChange = (speed) => {
    setPlaybackSpeed(speed);
  };

  const handleExport = () => {
    const exportData = {
      attacker_id: attackerId,
      events: events,
      kill_chain_phases: killChainPhases,
      export_timestamp: new Date().toISOString()
    };
    
    const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `replay_${attackerId}_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const currentEvent = events[currentIndex] || {};
  const progress = events.length > 0 ? (currentIndex / (events.length - 1)) * 100 : 0;

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Clock className="w-5 h-5" />
          Attack Replay Engine
        </h3>
        <button
          onClick={handleExport}
          className="bg-cyan-600 hover:bg-cyan-700 text-white px-3 py-1 rounded flex items-center gap-2 text-sm"
        >
          <Download className="w-4 h-4" />
          Export JSON
        </button>
      </div>

      {/* Timeline scrubber */}
      <div className="mb-4">
        <input
          type="range"
          min="0"
          max={events.length - 1 || 0}
          value={currentIndex}
          onChange={handleSeek}
          className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-500"
        />
        <div className="flex justify-between text-xs text-gray-400 mt-1">
          <span>0:00</span>
          <span>{currentIndex + 1} / {events.length}</span>
          <span>{Math.floor(duration / 60)}:{(duration % 60).toString().padStart(2, '0')}</span>
        </div>
      </div>

      {/* Kill chain phases timeline */}
      <div className="mb-4 flex gap-1 h-8">
        {killChainPhases.map((phase, idx) => (
          <div
            key={idx}
            className="flex-1 rounded flex items-center justify-center text-xs font-bold"
            style={{
              backgroundColor: phase === currentEvent.kill_chain_phase ? '#06b6d4' : '#374151',
              color: phase === currentEvent.kill_chain_phase ? '#000' : '#9ca3af'
            }}
          >
            {phase}
          </div>
        ))}
      </div>

      {/* Current event display */}
      <div className="bg-gray-800 rounded p-3 mb-4">
        <div className="grid grid-cols-2 gap-2 text-sm">
          <div>
            <span className="text-gray-400">Event Type:</span>
            <span className="text-white ml-2">{currentEvent.event_type || 'N/A'}</span>
          </div>
          <div>
            <span className="text-gray-400">Phase:</span>
            <span className="text-white ml-2">{currentEvent.kill_chain_phase || 'N/A'}</span>
          </div>
          <div>
            <span className="text-gray-400">Timestamp:</span>
            <span className="text-white ml-2">{currentEvent.timestamp || 'N/A'}</span>
          </div>
          <div>
            <span className="text-gray-400">Action:</span>
            <span className="text-white ml-2">{currentEvent.action || 'N/A'}</span>
          </div>
        </div>
      </div>

      {/* Playback controls */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <button
            onClick={handleSkipBack}
            className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
          >
            <SkipBack className="w-5 h-5" />
          </button>
          <button
            onClick={handlePlayPause}
            className="bg-cyan-600 hover:bg-cyan-700 text-white p-2 rounded"
          >
            {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
          </button>
          <button
            onClick={handleSkipForward}
            className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
          >
            <SkipForward className="w-5 h-5" />
          </button>
        </div>

        {/* Speed control */}
        <div className="flex items-center gap-1">
          {[0.5, 1, 2, 5, 10].map(speed => (
            <button
              key={speed}
              onClick={() => handleSpeedChange(speed)}
              className={`px-2 py-1 rounded text-sm ${
                playbackSpeed === speed
                  ? 'bg-cyan-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              {speed}x
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default AttackReplayEngine;
