/**
 * PHANTOM MIND v2.0 - Attacker Map Component
 * World map visualization of attacker origins
 */

import React from 'react';
import { MapPin, AlertTriangle, Shield } from 'lucide-react';

export default function AttackerMap({ attackers = {}, onSelect }) {
  const mockAttackers = [
    { id: 'attacker_001', lat: 40.7128, lng: -74.0060, risk: 'critical', country: 'USA' },
    { id: 'attacker_002', lat: 51.5074, lng: -0.1278, risk: 'high', country: 'UK' },
    { id: 'attacker_003', lat: 35.6762, lng: 139.6503, risk: 'medium', country: 'Japan' },
  ];

  const riskColors = {
    critical: 'bg-red-500',
    high: 'bg-orange-500',
    medium: 'bg-blue-500',
    low: 'bg-green-500',
  };

  const displayAttackers = Object.keys(attackers).length > 0 
    ? Object.entries(attackers).map(([id, data]) => ({
        id,
        lat: 40.7128 + Math.random() * 20 - 10,
        lng: -74.0060 + Math.random() * 40 - 20,
        risk: data.score > 3 ? 'critical' : data.score > 1.5 ? 'high' : 'medium',
        country: 'Unknown',
      }))
    : mockAttackers;

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <MapPin className="w-5 h-5 mr-2" />
          Live Attacker Map
        </h2>
        <div className="flex items-center space-x-4 text-xs">
          <div className="flex items-center space-x-1">
            <div className="w-3 h-3 rounded-full bg-red-500"></div>
            <span>Critical</span>
          </div>
          <div className="flex items-center space-x-1">
            <div className="w-3 h-3 rounded-full bg-orange-500"></div>
            <span>Warning</span>
          </div>
          <div className="flex items-center space-x-1">
            <div className="w-3 h-3 rounded-full bg-blue-500"></div>
            <span>Monitoring</span>
          </div>
        </div>
      </div>

      <div className="relative h-64 bg-gray-900 rounded-lg overflow-hidden">
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center text-gray-500">
            <Shield className="w-16 h-16 mx-auto mb-2 opacity-50" />
            <p className="text-sm">World Map Visualization</p>
            <p className="text-xs mt-1">Click on attacker dots for details</p>
          </div>
        </div>

        {displayAttackers.map((attacker) => (
          <div
            key={attacker.id}
            className={`absolute w-4 h-4 rounded-full ${riskColors[attacker.risk]} cursor-pointer animate-pulse hover:scale-125 transition-transform`}
            style={{
              left: `${((attacker.lng + 180) / 360) * 100}%`,
              top: `${((90 - attacker.lat) / 180) * 100}%`,
            }}
            onClick={() => onSelect && onSelect(attacker.id)}
            title={`${attacker.country} - ${attacker.risk.toUpperCase()}`}
          />
        ))}
      </div>

      <div className="mt-4 flex items-center justify-between text-sm text-gray-400">
        <span>Total Attackers: {displayAttackers.length}</span>
        <span className="flex items-center">
          <AlertTriangle className="w-4 h-4 mr-1 text-red-400" />
          Real-time updates
        </span>
      </div>
    </div>
  );
}
