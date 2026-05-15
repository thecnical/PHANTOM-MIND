/**
 * PHANTOM MIND v6.0 - Main Dashboard Component
 * Modern dashboard with v5.0/v6.0 components - Grok AI Powered
 */

import React, { useState } from 'react';
import { Shield, Activity, AlertTriangle, Brain, Menu, X } from 'lucide-react';
import ThreatIntelFeed from './ThreatIntelFeed';
import ThreatActorCard from './ThreatActorCard';
import AutonomousDefensePanel from './AutonomousDefensePanel';
import AIAssistantChat from './AIAssistantChat';
import ComplianceDashboard from './ComplianceDashboard';
import DailyBriefing from './DailyBriefing';
import { useThreatIntel } from '../hooks/useThreatIntel';
import { useAutonomous } from '../hooks/useAutonomous';
import { useAssistant } from '../hooks/useAssistant';
import { useCompliance } from '../hooks/useCompliance';

export default function MainDashboard() {
  const [selectedTab, setSelectedTab] = useState('dashboard');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  
  const { feed, cves, threatActors, loading: intelLoading } = useThreatIntel();
  const { rules, actions, stats, loading: autonomousLoading } = useAutonomous();
  const { sessions, stats: assistantStats, loading: assistantLoading } = useAssistant();
  const { reports, stats: complianceStats, loading: complianceLoading } = useCompliance();

  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: Shield },
    { id: 'threat-intel', label: 'Threat Intelligence', icon: AlertTriangle },
    { id: 'defense', label: 'Autonomous Defense', icon: Brain },
    { id: 'ai-assistant', label: 'AI Assistant', icon: Activity },
    { id: 'compliance', label: 'Compliance', icon: Shield },
    { id: 'briefing', label: 'Daily Briefing', icon: Brain },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 text-white">
      {/* Header */}
      <header className="bg-slate-900/80 backdrop-blur-xl border-b border-cyan-500/30 px-4 md:px-6 py-4 sticky top-0 z-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Shield className="w-8 h-8 text-cyan-400" />
            <div>
              <h1 className="text-xl md:text-2xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                PHANTOM MIND v6.0
              </h1>
              <p className="text-xs text-slate-400">Grok AI Powered Enterprise Security</p>
            </div>
          </div>
          
          {/* Mobile menu button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-lg bg-slate-800 hover:bg-slate-700"
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>

          {/* Desktop navigation */}
          <nav className="hidden md:flex items-center space-x-1">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => setSelectedTab(tab.id)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                  selectedTab === tab.id
                    ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/50'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                <span className="text-sm">{tab.label}</span>
              </button>
            ))}
          </nav>
        </div>

        {/* Mobile navigation */}
        {mobileMenuOpen && (
          <nav className="md:hidden mt-4 space-y-2">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => {
                  setSelectedTab(tab.id);
                  setMobileMenuOpen(false);
                }}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-all ${
                  selectedTab === tab.id
                    ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/50'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
              >
                <tab.icon className="w-5 h-5" />
                <span>{tab.label}</span>
              </button>
            ))}
          </nav>
        )}
      </header>

      {/* Main Content */}
      <main className="p-4 md:p-6 max-w-7xl mx-auto">
        {selectedTab === 'dashboard' && (
          <div className="space-y-6">
            {/* Daily Briefing */}
            <DailyBriefing tenantId="default" />
            
            {/* Quick Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-slate-800/50 backdrop-blur rounded-xl p-4 border border-slate-700">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-slate-400 text-sm">Active Threats</p>
                    <p className="text-2xl font-bold text-red-400">{cves?.length || 0}</p>
                  </div>
                  <AlertTriangle className="w-8 h-8 text-red-400" />
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur rounded-xl p-4 border border-slate-700">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-slate-400 text-sm">Defense Rules</p>
                    <p className="text-2xl font-bold text-cyan-400">{rules?.length || 0}</p>
                  </div>
                  <Shield className="w-8 h-8 text-cyan-400" />
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur rounded-xl p-4 border border-slate-700">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-slate-400 text-sm">AI Sessions</p>
                    <p className="text-2xl font-bold text-purple-400">{sessions?.length || 0}</p>
                  </div>
                  <Brain className="w-8 h-8 text-purple-400" />
                </div>
              </div>
              <div className="bg-slate-800/50 backdrop-blur rounded-xl p-4 border border-slate-700">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-slate-400 text-sm">Compliance Score</p>
                    <p className="text-2xl font-bold text-green-400">{complianceStats?.average_compliance_score?.toFixed(0) || 0}%</p>
                  </div>
                  <Activity className="w-8 h-8 text-green-400" />
                </div>
              </div>
            </div>

            {/* Threat Intelligence Feed */}
            <ThreatIntelFeed />
          </div>
        )}

        {selectedTab === 'threat-intel' && (
          <div className="space-y-6">
            <ThreatIntelFeed />
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {threatActors?.slice(0, 6).map(actor => (
                <ThreatActorCard key={actor.actor_id} actor={actor} />
              ))}
            </div>
          </div>
        )}

        {selectedTab === 'defense' && (
          <div className="space-y-6">
            <AutonomousDefensePanel />
          </div>
        )}

        {selectedTab === 'ai-assistant' && (
          <div className="space-y-6">
            <AIAssistantChat />
          </div>
        )}

        {selectedTab === 'compliance' && (
          <div className="space-y-6">
            <ComplianceDashboard />
          </div>
        )}

        {selectedTab === 'briefing' && (
          <div className="space-y-6">
            <DailyBriefing tenantId="default" />
          </div>
        )}
      </main>
    </div>
  );
}
