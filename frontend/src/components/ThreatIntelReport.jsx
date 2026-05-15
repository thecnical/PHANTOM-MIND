/**
 * PHANTOM MIND v2.0 - Threat Intel Report Component
 * Comprehensive threat intelligence report
 */

import React, { useState } from 'react';
import { FileText, Shield, AlertTriangle, CheckCircle } from 'lucide-react';

export default function ThreatIntelReport({ attackerId }) {
  const [activeTab, setActiveTab] = useState('dossier');

  const tabs = ['dossier', 'exposure', 'recommendations'];

  return (
    <div className="bg-gray-800 rounded-lg border border-cyan-500 p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-cyan-400 flex items-center">
          <FileText className="w-5 h-5 mr-2" />
          Threat Intel Report
        </h2>
        <span className="text-xs text-gray-400 font-mono">{attackerId}</span>
      </div>

      <div className="flex space-x-2 mb-4">
        {tabs.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-3 py-1 rounded text-sm capitalize ${
              activeTab === tab
                ? 'bg-cyan-500 text-white'
                : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      <div className="bg-gray-900 rounded-lg p-4">
        {activeTab === 'dossier' && (
          <div className="space-y-3">
            <div className="flex items-center space-x-2">
              <Shield className="w-4 h-4 text-cyan-400" />
              <span className="text-sm text-gray-400">Origin</span>
              <span className="text-sm text-white">Unknown IP (192.168.1.100)</span>
            </div>
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-orange-400" />
              <span className="text-sm text-gray-400">Tactics</span>
              <span className="text-sm text-white">Port Scanning, Vulnerability Probing</span>
            </div>
            <div className="flex items-center space-x-2">
              <FileText className="w-4 h-4 text-purple-400" />
              <span className="text-sm text-gray-400">Infrastructure</span>
              <span className="text-sm text-white">Single IP, No known C2</span>
            </div>
          </div>
        )}

        {activeTab === 'exposure' && (
          <div className="space-y-3">
            <div>
              <span className="text-sm text-gray-400 block mb-1">Risk Score</span>
              <div className="flex items-center space-x-2">
                <div className="w-full bg-gray-700 rounded-full h-3">
                  <div className="bg-orange-500 h-3 rounded-full" style={{ width: '65%' }} />
                </div>
                <span className="text-sm font-mono text-orange-400">65/100</span>
              </div>
            </div>
            <div>
              <span className="text-sm text-gray-400 block mb-1">Exposed Ports</span>
              <div className="flex flex-wrap gap-1">
                <span className="px-2 py-1 bg-gray-700 rounded text-xs">22 (SSH)</span>
                <span className="px-2 py-1 bg-gray-700 rounded text-xs">80 (HTTP)</span>
                <span className="px-2 py-1 bg-gray-700 rounded text-xs">443 (HTTPS)</span>
              </div>
            </div>
            <div>
              <span className="text-sm text-gray-400 block mb-1">Data at Risk</span>
              <span className="text-sm text-white">User credentials, configuration files</span>
            </div>
          </div>
        )}

        {activeTab === 'recommendations' && (
          <div className="space-y-2">
            <div className="flex items-start space-x-2">
              <CheckCircle className="w-4 h-4 text-green-400 mt-0.5" />
              <div>
                <span className="text-sm text-white block">Block IP Address</span>
                <span className="text-xs text-gray-400">Immediate action recommended</span>
              </div>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle className="w-4 h-4 text-green-400 mt-0.5" />
              <div>
                <span className="text-sm text-white block">Deploy Honeypot</span>
                <span className="text-xs text-gray-400">Monitor further activity</span>
              </div>
            </div>
            <div className="flex items-start space-x-2">
              <CheckCircle className="w-4 h-4 text-green-400 mt-0.5" />
              <div>
                <span className="text-sm text-white block">Enable Deep Inspection</span>
                <span className="text-xs text-gray-400">Analyze packet payloads</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
