/**
 * PHANTOM MIND v3.0 - Decision Chain Visualizer
 * Shows 3-stage AI brain reasoning in real-time
 * Stage 1 → Stage 2 → Stage 3 animated flow
 * Confidence scores for each stage
 * Expandable: click stage to see full AI reasoning
 * Updates on each new attacker event
 */

import React, { useState, useEffect } from 'react';
import { Brain, ChevronDown, ChevronRight, Zap } from 'lucide-react';

const DecisionChainVisualizer = ({ attackerId, mockMode = false }) => {
  const [chainData, setChainData] = useState(null);
  const [expandedStage, setExpandedStage] = useState(null);
  const [isAnimating, setIsAnimating] = useState(false);

  // Mock data for development
  const mockChainData = {
    execution_id: 'exec-123',
    timestamp: new Date().toISOString(),
    triage_report: {
      attacker_id: 'attacker-1',
      severity: 'HIGH',
      event_type: 'PORT_SCAN',
      confidence: 0.85,
      reasoning: 'Multiple port scan patterns detected from same source IP within short timeframe'
    },
    strategy_decision: {
      strategy_id: 'DELAY',
      strategy_name: 'Temporal Delay Strategy',
      confidence: 0.78,
      description: 'Apply temporal delay to slow down attacker and allow analysis',
      playbook_actions: ['apply_temporal_delay', 'enable_deep_detection', 'log_all_actions']
    },
    layer_instructions: {
      temporal: { action: 'apply_delay', duration: 480 },
      deep_detection: { action: 'enable', mode: 'full' },
      psychographic: { action: 'profile', depth: 'deep' }
    },
    expected_outcomes: ['delay_attacker', 'gather_intelligence', 'detect_techniques']
  };

  useEffect(() => {
    if (mockMode) {
      setChainData(mockChainData);
      setIsAnimating(true);
      setTimeout(() => setIsAnimating(false), 2000);
    } else {
      // Fetch real data from API
      fetch(`/api/decision-chain/${attackerId}`)
        .then(res => res.json())
        .then(data => {
          setChainData(data);
          setIsAnimating(true);
          setTimeout(() => setIsAnimating(false), 2000);
        })
        .catch(err => console.error('Error fetching decision chain:', err));
    }
  }, [attackerId, mockMode]);

  const toggleStage = (stage) => {
    setExpandedStage(expandedStage === stage ? null : stage);
  };

  const getStageColor = (confidence) => {
    if (confidence >= 0.8) return 'border-green-500 bg-green-500/10';
    if (confidence >= 0.6) return 'border-yellow-500 bg-yellow-500/10';
    if (confidence >= 0.4) return 'border-orange-500 bg-orange-500/10';
    return 'border-red-500 bg-red-500/10';
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-400';
    if (confidence >= 0.6) return 'text-yellow-400';
    if (confidence >= 0.4) return 'text-orange-400';
    return 'text-red-400';
  };

  if (!chainData) {
    return (
      <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2 mb-4">
          <Brain className="w-5 h-5" />
          Decision Chain Visualizer
        </h3>
        <div className="text-gray-400 text-center py-8">Loading decision chain...</div>
      </div>
    );
  }

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Brain className="w-5 h-5" />
          Decision Chain Visualizer
        </h3>
        {isAnimating && (
          <div className="flex items-center gap-2 text-cyan-400 text-sm">
            <Zap className="w-4 h-4 animate-pulse" />
            Processing
          </div>
        )}
      </div>

      {/* Decision Chain Flow */}
      <div className="flex items-center gap-2 mb-4">
        {/* Stage 1: Triage */}
        <div
          className={`flex-1 border-2 rounded-lg p-3 cursor-pointer transition-all ${getStageColor(chainData.triage_report.confidence)} ${expandedStage === 'triage' ? 'expanded' : ''}`}
          onClick={() => toggleStage('triage')}
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-white font-bold text-sm">Stage 1: Triage</div>
            <div className={`font-bold ${getConfidenceColor(chainData.triage_report.confidence)}`}>
              {(chainData.triage_report.confidence * 100).toFixed(0)}%
            </div>
          </div>
          <div className="text-gray-300 text-xs mb-1">{chainData.triage_report.severity}</div>
          <div className="text-gray-400 text-xs">{chainData.triage_report.event_type}</div>
          {expandedStage === 'triage' && (
            <div className="mt-2 pt-2 border-t border-gray-600">
              <div className="text-gray-300 text-xs">{chainData.triage_report.reasoning}</div>
            </div>
          )}
        </div>

        <div className="text-cyan-500 text-2xl">→</div>

        {/* Stage 2: Strategy */}
        <div
          className={`flex-1 border-2 rounded-lg p-3 cursor-pointer transition-all ${getStageColor(chainData.strategy_decision.confidence)} ${expandedStage === 'strategy' ? 'expanded' : ''}`}
          onClick={() => toggleStage('strategy')}
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-white font-bold text-sm">Stage 2: Strategy</div>
            <div className={`font-bold ${getConfidenceColor(chainData.strategy_decision.confidence)}`}>
              {(chainData.strategy_decision.confidence * 100).toFixed(0)}%
            </div>
          </div>
          <div className="text-gray-300 text-xs mb-1">{chainData.strategy_decision.strategy_name}</div>
          <div className="text-gray-400 text-xs">{chainData.strategy_decision.strategy_id}</div>
          {expandedStage === 'strategy' && (
            <div className="mt-2 pt-2 border-t border-gray-600">
              <div className="text-gray-300 text-xs mb-1">{chainData.strategy_decision.description}</div>
              <div className="text-gray-400 text-xs">
                Actions: {chainData.strategy_decision.playbook_actions.join(', ')}
              </div>
            </div>
          )}
        </div>

        <div className="text-cyan-500 text-2xl">→</div>

        {/* Stage 3: Execution */}
        <div
          className={`flex-1 border-2 rounded-lg p-3 cursor-pointer transition-all ${getStageColor(0.85)} ${expandedStage === 'execution' ? 'expanded' : ''}`}
          onClick={() => toggleStage('execution')}
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-white font-bold text-sm">Stage 3: Execution</div>
            <div className={`font-bold ${getConfidenceColor(0.85)}`}>85%</div>
          </div>
          <div className="text-gray-300 text-xs mb-1">{chainData.execution_id}</div>
          <div className="text-gray-400 text-xs">{Object.keys(chainData.layer_instructions).length} layers</div>
          {expandedStage === 'execution' && (
            <div className="mt-2 pt-2 border-t border-gray-600">
              <div className="text-gray-300 text-xs mb-1">Layer Instructions:</div>
              {Object.entries(chainData.layer_instructions).map(([layer, instr]) => (
                <div key={layer} className="text-gray-400 text-xs">
                  {layer}: {JSON.stringify(instr)}
                </div>
              ))}
              <div className="text-gray-300 text-xs mt-2">
                Expected: {chainData.expected_outcomes.join(', ')}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Expand/Collapse All */}
      <div className="flex gap-2 mb-4">
        <button
          onClick={() => setExpandedStage(expandedStage ? null : 'all')}
          className="text-xs text-cyan-400 hover:text-cyan-300"
        >
          {expandedStage ? 'Collapse All' : 'Expand All'}
        </button>
      </div>

      {/* Execution Summary */}
      <div className="bg-gray-800 rounded p-3">
        <div className="text-white font-bold text-sm mb-2">Execution Summary</div>
        <div className="grid grid-cols-2 gap-2 text-xs">
          <div>
            <span className="text-gray-400">Execution ID:</span>
            <span className="text-white ml-2">{chainData.execution_id}</span>
          </div>
          <div>
            <span className="text-gray-400">Timestamp:</span>
            <span className="text-white ml-2">{new Date(chainData.timestamp).toLocaleTimeString()}</span>
          </div>
          <div>
            <span className="text-gray-400">Total Confidence:</span>
            <span className={`ml-2 ${getConfidenceColor((chainData.triage_report.confidence + chainData.strategy_decision.confidence) / 2)}`}>
              {((chainData.triage_report.confidence + chainData.strategy_decision.confidence) / 2 * 100).toFixed(0)}%
            </span>
          </div>
          <div>
            <span className="text-gray-400">Attacker ID:</span>
            <span className="text-white ml-2">{chainData.triage_report.attacker_id}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DecisionChainVisualizer;
