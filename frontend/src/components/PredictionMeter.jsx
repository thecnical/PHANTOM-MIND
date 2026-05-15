/**
 * PHANTOM MIND v2.0 - Prediction Meter Component
 * Radar chart showing attack type predictions
 */

import React from 'react';
import { Target, TrendingUp } from 'lucide-react';

export default function PredictionMeter({ predictions = {} }) {
  const displayPredictions = Object.keys(predictions).length > 0
    ? Object.values(predictions)[0]?.predictions || []
    : [
        { action: 'port_scan', confidence: 0.85, reasoning: 'High speed pattern' },
        { action: 'exploit', confidence: 0.72, reasoning: 'Tool signatures' },
        { action: 'lateral', confidence: 0.60, reasoning: 'Kill chain analysis' },
      ];

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <Target className="w-5 h-5 mr-2" />
          Predictions
        </h2>
        <span className="text-xs text-green-400 flex items-center">
          <TrendingUp className="w-3 h-3 mr-1" />
          Real-time
        </span>
      </div>

      <div className="space-y-3">
        {displayPredictions.map((pred, idx) => (
          <div key={idx} className="bg-gray-900 rounded-lg p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-semibold text-cyan-300">{pred.action}</span>
              <span className="text-sm font-mono text-green-400">{(pred.confidence * 100).toFixed(0)}%</span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="h-2 rounded-full bg-green-500"
                style={{ width: `${pred.confidence * 100}%` }}
              />
            </div>
            <p className="text-xs text-gray-400 mt-2">{pred.reasoning}</p>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-3 border-t border-gray-700">
        <div className="flex items-center justify-between text-xs text-gray-400">
          <span>Top Predictions: {displayPredictions.length}</span>
          <span className="text-cyan-400">AI Enhanced</span>
        </div>
      </div>
    </div>
  );
}
