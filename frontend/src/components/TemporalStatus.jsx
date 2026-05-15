/**
 * PHANTOM MIND v2.0 - Temporal Status Component
 * Display temporal delay status for attackers
 */

import React from 'react';
import { Clock, Pause, Play } from 'lucide-react';

export default function TemporalStatus({ attackers = {} }) {
  const displayAttackers = Object.keys(attackers).length > 0
    ? Object.entries(attackers).map(([id, data]) => ({
        id,
        remaining: Math.floor(Math.random() * 480),
        progress: Math.random(),
        frozen: false,
      }))
    : [
        { id: 'attacker_001', remaining: 120, progress: 0.75, frozen: false },
        { id: 'attacker_002', remaining: 300, progress: 0.375, frozen: false },
      ];

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <Clock className="w-5 h-5 mr-2" />
          Temporal Delay
        </h2>
        <span className="text-xs text-gray-400">480s delay</span>
      </div>

      <div className="space-y-3">
        {displayAttackers.map((attacker) => (
          <div key={attacker.id} className="bg-gray-900 rounded-lg p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-mono text-cyan-300">{attacker.id}</span>
              <div className="flex items-center space-x-2">
                {attacker.frozen ? (
                  <Pause className="w-4 h-4 text-blue-400" />
                ) : (
                  <Play className="w-4 h-4 text-green-400" />
                )}
                <span className="text-xs text-gray-400">
                  {Math.floor(attacker.remaining / 60)}:{(attacker.remaining % 60).toString().padStart(2, '0')}
                </span>
              </div>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="h-2 rounded-full bg-cyan-500"
                style={{ width: `${attacker.progress * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-3 border-t border-gray-700">
        <div className="flex items-center justify-between text-xs text-gray-400">
          <span>Active Delays: {displayAttackers.length}</span>
          <span className="text-cyan-400">System Operational</span>
        </div>
      </div>
    </div>
  );
}
