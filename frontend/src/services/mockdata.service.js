/**
 * PHANTOM MIND v2.0 - Mock Data Service
 * Provides mock data for development and testing
 */

class MockDataService {
  getAttackers() {
    return [
      {
        attacker_id: 'attacker_001',
        first_seen: '2026-01-01T00:00:00',
        action_count: 45,
        last_action: '2026-01-01T00:15:00',
        ip: '192.168.1.100',
        score: 3.2,
      },
      {
        attacker_id: 'attacker_002',
        first_seen: '2026-01-01T00:05:00',
        action_count: 28,
        last_action: '2026-01-01T00:12:00',
        ip: '10.0.0.50',
        score: 1.8,
      },
    ];
  }

  getProfiles() {
    return {
      attacker_001: {
        attacker_id: 'attacker_001',
        classification: 'SCRIPT_KIDDIE',
        confidence: 0.85,
        speed_score: 92.0,
        knowledge_level: 25,
        tool_signatures: ['nmap', 'curl'],
        timing_pattern: 'variable',
        persistence_score: 4.5,
        burst_detected: true,
        counter_strategy: 'Deploy honeypots',
        threat_level: 'MEDIUM',
      },
      attacker_002: {
        attacker_id: 'attacker_002',
        classification: 'APT_AGENT',
        confidence: 0.78,
        speed_score: 35.0,
        knowledge_level: 75,
        tool_signatures: ['metasploit', 'burpsuite'],
        timing_pattern: 'moderate',
        persistence_score: 2.8,
        burst_detected: false,
        counter_strategy: 'Deep inspection',
        threat_level: 'HIGH',
      },
    };
  }

  getPredictions() {
    return {
      attacker_001: {
        attacker_id: 'attacker_001',
        predictions: [
          { action: 'random_port_scan', confidence: 0.88, reasoning: 'SCRIPT_KIDDIE pattern' },
          { action: 'vulnerability_scan', confidence: 0.72, reasoning: 'High speed activity' },
          { action: 'exploit_attempt', confidence: 0.65, reasoning: 'Burst behavior' },
        ],
        classification: 'SCRIPT_KIDDIE',
        generated_at: '2026-01-01T00:15:00',
        horizon_minutes: 30,
      },
      attacker_002: {
        attacker_id: 'attacker_002',
        predictions: [
          { action: 'lateral_movement', confidence: 0.82, reasoning: 'APT kill chain' },
          { action: 'persistence', confidence: 0.78, reasoning: 'Methodical approach' },
          { action: 'data_exfiltration', confidence: 0.70, reasoning: 'Knowledge level' },
        ],
        classification: 'APT_AGENT',
        generated_at: '2026-01-01T00:12:00',
        horizon_minutes: 30,
      },
    };
  }

  getAlerts() {
    return [
      {
        id: 'alert_001',
        level: 'CRITICAL',
        message: 'Attacker temporal delay complete, action imminent',
        attacker_id: 'attacker_001',
        timestamp: '2026-01-01T00:08:00',
        type: 'temporal_release_complete',
        acknowledged: false,
      },
      {
        id: 'alert_002',
        level: 'WARNING',
        message: 'Attacker_002 will be released in 60 seconds',
        attacker_id: 'attacker_002',
        timestamp: '2026-01-01T00:07:00',
        type: 'temporal_release_imminent',
        acknowledged: false,
      },
      {
        id: 'alert_003',
        level: 'INFO',
        message: 'New attacker detected',
        attacker_id: 'attacker_003',
        timestamp: '2026-01-01T00:10:00',
        type: 'new_attacker',
        acknowledged: false,
      },
    ];
  }

  getTemporalStatus() {
    return {
      attacker_001: {
        attacker_id: 'attacker_001',
        snapshot_id: 'attacker_001_1234567890',
        is_frozen: false,
        delay_seconds: 480,
        elapsed_seconds: 480,
        remaining_seconds: 0,
        progress: 1.0,
        status: 'released',
      },
      attacker_002: {
        attacker_id: 'attacker_002',
        snapshot_id: 'attacker_002_1234567891',
        is_frozen: false,
        delay_seconds: 480,
        elapsed_seconds: 300,
        remaining_seconds: 180,
        progress: 0.625,
        status: 'delayed',
      },
    };
  }

  getAIBattleStatus() {
    return {
      total_battles: 5,
      active_battles: 2,
      defender_wins: 3,
      attacker_wins: 2,
      win_rate: 0.6,
      adversarial_payloads: 12,
      detection_rate: 0.85,
    };
  }

  getGlobalThreatModel() {
    return {
      global_risk_level: 'HIGH',
      active_attackers: 3,
      total_alerts: 15,
      layer_contributions: {
        schrodinger: 25,
        psychographic: 30,
        temporal: 20,
        predictive: 15,
        ai_vs_ai: 10,
      },
    };
  }
}

export const mockDataService = new MockDataService();
