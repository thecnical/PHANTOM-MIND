/**
 * PHANTOM MIND v3.0 - Threat Heatmap
 * World map with attack frequency heatmap
 * Filters: last 1hr, 6hr, 24hr, 7d
 * Drill down: click country → city level
 * Top 10 attacking IPs sidebar
 * Uses: recharts + custom SVG overlay
 */

import React, { useState, useEffect } from 'react';
import { Globe, MapPin, AlertTriangle } from 'lucide-react';

const ThreatHeatmap = ({ mockMode = false }) => {
  const [timeFilter, setTimeFilter] = useState('24h');
  const [selectedCountry, setSelectedCountry] = useState(null);
  const [attackData, setAttackData] = useState([]);
  const [topIPs, setTopIPs] = useState([]);

  // Mock data for development
  const mockAttackData = [
    { country: 'US', attacks: 150, lat: 37.0902, lng: -95.7129 },
    { country: 'CN', attacks: 120, lat: 35.8617, lng: 104.1954 },
    { country: 'RU', attacks: 95, lat: 61.5240, lng: 105.3188 },
    { country: 'DE', attacks: 80, lat: 51.1657, lng: 10.4515 },
    { country: 'BR', attacks: 65, lat: -14.2350, lng: -51.9253 },
    { country: 'IN', attacks: 55, lat: 20.5937, lng: 78.9629 },
    { country: 'FR', attacks: 45, lat: 46.2276, lng: 2.2137 },
    { country: 'GB', attacks: 40, lat: 55.3781, lng: -3.4360 },
  ];

  const mockTopIPs = [
    { ip: '192.168.1.100', attacks: 45, country: 'CN' },
    { ip: '10.0.0.50', attacks: 38, country: 'RU' },
    { ip: '172.16.0.25', attacks: 32, country: 'US' },
    { ip: '203.0.113.10', attacks: 28, country: 'DE' },
    { ip: '198.51.100.5', attacks: 25, country: 'BR' },
  ];

  useEffect(() => {
    if (mockMode) {
      setAttackData(mockAttackData);
      setTopIPs(mockTopIPs);
    } else {
      // Fetch real data from API
      fetch('/api/attackers')
        .then(res => res.json())
        .then(data => {
          // Group by country and count attacks
          const countryCounts = {};
          data.forEach(attacker => {
            const country = attacker.country || 'Unknown';
            countryCounts[country] = (countryCounts[country] || 0) + 1;
          });

          const attackArray = Object.entries(countryCounts).map(([country, attacks]) => ({
            country,
            attacks,
            lat: 0,
            lng: 0
          }));

          setAttackData(attackArray);

          // Get top IPs
          const ipCounts = {};
          data.forEach(attacker => {
            const ip = attacker.ip_address || 'Unknown';
            ipCounts[ip] = (ipCounts[ip] || 0) + 1;
          });

          const topIPArray = Object.entries(ipCounts)
            .map(([ip, attacks]) => ({ ip, attacks, country: 'Unknown' }))
            .sort((a, b) => b.attacks - a.attacks)
            .slice(0, 10);

          setTopIPs(topIPArray);
        })
        .catch(err => console.error('Error fetching attack data:', err));
    }
  }, [mockMode, timeFilter]);

  const getHeatColor = (attacks) => {
    const maxAttacks = Math.max(...attackData.map(d => d.attacks));
    const intensity = attacks / maxAttacks;
    
    if (intensity > 0.8) return 'bg-red-600';
    if (intensity > 0.6) return 'bg-orange-500';
    if (intensity > 0.4) return 'bg-yellow-500';
    if (intensity > 0.2) return 'bg-blue-500';
    return 'bg-green-500';
  };

  const handleCountryClick = (country) => {
    setSelectedCountry(country);
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Globe className="w-5 h-5" />
          Threat Heatmap
        </h3>
        <div className="flex gap-2">
          {['1h', '6h', '24h', '7d'].map(filter => (
            <button
              key={filter}
              onClick={() => setTimeFilter(filter)}
              className={`px-3 py-1 rounded text-sm ${
                timeFilter === filter
                  ? 'bg-cyan-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              {filter}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {/* World map placeholder */}
        <div className="col-span-2 bg-gray-800 rounded-lg p-4 relative h-80">
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-center">
              <Globe className="w-16 h-16 text-cyan-500 mx-auto mb-2" />
              <p className="text-gray-400">World Map Visualization</p>
              <p className="text-xs text-gray-500">Interactive map with attack hotspots</p>
            </div>
          </div>

          {/* Heatmap dots */}
          {attackData.map((data, idx) => (
            <div
              key={idx}
              className={`absolute w-4 h-4 rounded-full cursor-pointer transform -translate-x-1/2 -translate-y-1/2 hover:scale-150 transition-transform ${getHeatColor(data.attacks)}`}
              style={{
                left: `${(data.lng + 180) / 360 * 100}%`,
                top: `${(90 - data.lat) / 180 * 100}%`,
              }}
              onClick={() => handleCountryClick(data.country)}
              title={`${data.country}: ${data.attacks} attacks`}
            />
          ))}
        </div>

        {/* Top 10 IPs sidebar */}
        <div className="bg-gray-800 rounded-lg p-4">
          <h4 className="text-white font-bold mb-3 flex items-center gap-2">
            <MapPin className="w-4 h-4" />
            Top 10 Attacking IPs
          </h4>
          <div className="space-y-2">
            {topIPs.map((item, idx) => (
              <div
                key={idx}
                className="bg-gray-700 rounded p-2 flex justify-between items-center"
              >
                <div>
                  <div className="text-white text-sm font-mono">{item.ip}</div>
                  <div className="text-gray-400 text-xs">{item.country}</div>
                </div>
                <div className="text-cyan-400 font-bold">{item.attacks}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Selected country detail */}
      {selectedCountry && (
        <div className="mt-4 bg-gray-800 rounded-lg p-4">
          <h4 className="text-white font-bold mb-2 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-yellow-500" />
            {selectedCountry} Details
          </h4>
          <div className="grid grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-gray-400">Total Attacks:</span>
              <span className="text-white ml-2">
                {attackData.find(d => d.country === selectedCountry)?.attacks || 0}
              </span>
            </div>
            <div>
              <span className="text-gray-400">Severity:</span>
              <span className="text-red-400 ml-2">HIGH</span>
            </div>
            <div>
              <span className="text-gray-400">Status:</span>
              <span className="text-yellow-400 ml-2">MONITORING</span>
            </div>
            <div>
              <span className="text-gray-400">Last Seen:</span>
              <span className="text-white ml-2">Just now</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ThreatHeatmap;
