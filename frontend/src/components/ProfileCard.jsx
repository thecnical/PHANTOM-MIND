/**
 * PHANTOM MIND v2.0 - Profile Card Component
 * Display attacker profile information
 */

import React from 'react';
import { User, Shield, Activity, Clock, Zap } from 'lucide-react';

export default function ProfileCard({ attackerId, profile = {} }) {
  const classificationColors = {
    SCRIPT_KIDDIE: 'bg-red-500',
    APT_AGENT: 'bg-orange-500',
    INSIDER_THREAT: 'bg-purple-500',
    AI_POWERED_BOT: 'bg-cyan-500',
    UNKNOWN: 'bg-gray-500',
  };

  const threatLevelColor = profile.threat_level === 'CRITICAL' ? 'text-red-400' :
                           profile.threat_level === 'HIGH' ? 'text-orange-400' :
                           profile.threat_level === 'MEDIUM' ? 'text-yellow-400' : 'text-green-400';

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <User className="w-5 h-5 mr-2" />
          Attacker Profile
        </h2>
        <span className={`px-2 py-1 rounded text-xs font-bold text-white ${classificationColors[profile.classification] || classificationColors.UNKNOWN}`}>
          {profile.classification || 'UNKNOWN'}
        </span>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-400">Attacker ID</span>
          <span className="text-sm font-mono">{attackerId}</span>
        </div>

        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm text-gray-400">Threat Level</span>
            <span className={`text-sm font-bold ${threatLevelColor}`}>{profile.threat_level || 'LOW'}</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className={`h-2 rounded-full ${profile.threat_level === 'CRITICAL' ? 'bg-red-500' : profile.threat_level === 'HIGH' ? 'bg-orange-500' : 'bg-green-500'}`}
              style={{ width: `${(profile.confidence || 0) * 100}%` }}
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2 text-sm">
          <div className="flex items-center space-x-2">
            <Activity className="w-4 h-4 text-cyan-400" />
            <div>
              <span className="text-gray-400 block text-xs">Speed</span>
              <span className="font-mono">{profile.speed_score?.toFixed(0) || 0}</span>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Shield className="w-4 h-4 text-purple-400" />
            <div>
              <span className="text-gray-400 block text-xs">Knowledge</span>
              <span className="font-mono">{profile.knowledge_level || 0}</span>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Zap className="w-4 h-4 text-yellow-400" />
            <div>
              <span className="text-gray-400 block text-xs">Confidence</span>
              <span className="font-mono">{(profile.confidence * 100)?.toFixed(0)}%</span>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Clock className="w-4 h-4 text-green-400" />
            <div>
              <span className="text-gray-400 block text-xs">Actions</span>
              <span className="font-mono">{profile.actions_analyzed || 0}</span>
            </div>
          </div>
        </div>

        <div className="pt-2 border-t border-gray-700">
          <span className="text-sm text-gray-400 block mb-1">Counter Strategy</span>
          <span className="text-sm text-cyan-300">{profile.counter_strategy || 'Monitor'}</span>
        </div>

        <div>
          <span className="text-sm text-gray-400 block mb-1">Tools</span>
          <div className="flex flex-wrap gap-1">
            {(profile.tool_signatures || []).map((tool, idx) => (
              <span key={idx} className="px-2 py-1 bg-gray-700 rounded text-xs">
                {tool}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
