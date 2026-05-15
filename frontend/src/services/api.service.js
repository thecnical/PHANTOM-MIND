/**
 * PHANTOM MIND v2.0 - API Service
 * REST API client for backend communication
 */

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  async get(endpoint) {
    try {
      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('API GET error:', error);
      throw error;
    }
  }

  async post(endpoint, data) {
    try {
      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('API POST error:', error);
      throw error;
    }
  }

  async put(endpoint, data) {
    try {
      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('API PUT error:', error);
      throw error;
    }
  }

  async delete(endpoint) {
    try {
      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('API DELETE error:', error);
      throw error;
    }
  }

  // Attackers
  async getAttackers() {
    return this.get('/api/attackers/');
  }

  async getAttacker(attackerId) {
    return this.get(`/api/attackers/${attackerId}`);
  }

  async processAction(actionData) {
    return this.post('/api/attackers/action', actionData);
  }

  async resetAttacker(attackerId) {
    return this.post(`/api/attackers/${attackerId}/reset`, { attacker_id: attackerId });
  }

  // Predictions
  async getPredictions() {
    return this.get('/api/predictions/');
  }

  async getAttackerPredictions(attackerId) {
    return this.get(`/api/predictions/${attackerId}`);
  }

  // Alerts
  async getAlerts() {
    return this.get('/api/alerts/');
  }

  async acknowledgeAlert(alertId) {
    return this.post(`/api/alerts/${alertId}/acknowledge`, { alert_id: alertId });
  }

  // System
  async getDashboard() {
    return this.get('/api/dashboard');
  }

  async getSystemStatus() {
    return this.get('/api/system/status');
  }

  async healthCheck() {
    return this.get('/health');
  }
}

export const apiService = new ApiService();
