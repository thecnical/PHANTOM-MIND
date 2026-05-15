/**
 * PHANTOM MIND v5.0 - Threat Actor Card
 * Display threat actor profile with techniques and indicators
 */

import React, { useState, useEffect } from 'react';
import { User, MapPin, Activity, AlertCircle } from 'lucide-react';

const ThreatActorCard = ({ actorId }) => {
  const [actor, setActor] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (actorId) {
      fetchActor();
    }
  }, [actorId]);

  const fetchActor = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/intel/actors`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      const actorData = data.find(a => a.actor_id === actorId);
      setActor(actorData);
    } catch (err) {
      console.error('Error fetching threat actor:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-4">Loading...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-red-400 text-center py-4">Error: {error}</div>
      </div>
    );
  }

  if (!actor) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <div className="text-gray-400 text-center py-4">No actor selected</div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center gap-3 mb-4">
        <div className="bg-red-900/50 p-3 rounded-full">
          <User className="w-6 h-6 text-red-400" />
        </div>
        <div>
          <h3 className="text-white font-bold">{actor.name}</h3>
          <div className="text-gray-400 text-sm">{actor.actor_id}</div>
        </div>
      </div>

      <div className="space-y-3">
        <div className="bg-gray-800 rounded p-3">
          <div className="flex items-center gap-2 mb-1">
            <Activity className="w-4 h-4 text-cyan-400" />
            <span className="text-gray-400 text-sm">Motivation</span>
          </div>
          <div className="text-white font-bold">{actor.motivation}</div>
        </div>

        <div className="bg-gray-800 rounded p-3">
          <div className="flex items-center gap-2 mb-1">
            <AlertCircle className="w-4 h-4 text-yellow-400" />
            <span className="text-gray-400 text-sm">Sophistication</span>
          </div>
          <div className="text-white font-bold">{actor.sophistication}</div>
        </div>

        <div className="bg-gray-800 rounded p-3">
          <div className="flex items-center gap-2 mb-1">
            <MapPin className="w-4 h-4 text-green-400" />
            <span className="text-gray-400 text-sm">Countries</span>
          </div>
          <div className="flex flex-wrap gap-1">
            {actor.countries.map((country, idx) => (
              <span key={idx} className="bg-gray-700 px-2 py-1 rounded text-xs text-white">
                {country}
              </span>
            ))}
          </div>
        </div>

        <div className="bg-gray-800 rounded p-3">
          <div className="text-gray-400 text-sm mb-2">MITRE Techniques</div>
          <div className="flex flex-wrap gap-1">
            {actor.techniques.slice(0, 8).map((tech, idx) => (
              <span key={idx} className="bg-cyan-900/50 text-cyan-400 px-2 py-1 rounded text-xs font-bold">
                {tech}
              </span>
            ))}
          </div>
        </div>

        <div className="text-gray-500 text-xs">
          First seen: {actor.first_seen} • Last seen: {actor.last_seen}
        </div>
      </div>
    </div>
  );
};

export default ThreatActorCard;
