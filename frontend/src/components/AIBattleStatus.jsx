/**
 * PHANTOM MIND v2.0 - AI Battle Status Component
 * Display AI vs AI battle statistics
 */

import React from 'react';
import { Brain, Sword, Shield } from 'lucide-react';

export default function AIBattleStatus() {
  const battleStats = {
    totalBattles: 5,
    activeBattles: 2,
    defenderWins: 3,
    attackerWins: 2,
    winRate: 0.6,
    adversarialPayloads: 12,
    detectionRate: 0.85,
  };

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <Brain className="w-5 h-5 mr-2" />
          AI Battle Arena
        </h2>
        <span className="text-xs text-purple-400">AI vs AI</span>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-900 rounded-lg p-3 text-center">
          <Shield className="w-8 h-8 mx-auto mb-2 text-green-400" />
          <div className="text-2xl font-bold text-green-400">{battleStats.defenderWins}</div>
          <div className="text-xs text-gray-400">Defender Wins</div>
        </div>
        <div className="bg-gray-900 rounded-lg p-3 text-center">
          <Sword className="w-8 h-8 mx-auto mb-2 text-red-400" />
          <div className="text-2xl font-bold text-red-400">{battleStats.attackerWins}</div>
          <div className="text-xs text-gray-400">Attacker Wins</div>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Win Rate</span>
          <span className="text-green-400 font-mono">{(battleStats.winRate * 100).toFixed(0)}%</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Detection Rate</span>
          <span className="text-cyan-400 font-mono">{(battleStats.detectionRate * 100).toFixed(0)}%</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Active Battles</span>
          <span className="text-purple-400 font-mono">{battleStats.activeBattles}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Adversarial Payloads</span>
          <span className="text-yellow-400 font-mono">{battleStats.adversarialPayloads}</span>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-gray-700">
        <div className="flex items-center justify-between text-xs text-gray-400">
          <span>Total Battles: {battleStats.totalBattles}</span>
          <span className="text-cyan-400">System Active</span>
        </div>
      </div>
    </div>
  );
}
