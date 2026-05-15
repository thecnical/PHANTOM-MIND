/**
 * PHANTOM MIND v4.0 - useTenant Hook
 * Custom React hook for tenant management
 */

import { useState, useEffect, useCallback } from 'react';

export const useTenant = () => {
  const [tenant, setTenant] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchTenant = useCallback(async (tenantId) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/auth/me?tenant_id=${tenantId}`);
      if (!response.ok) throw new Error('Failed to fetch tenant');
      const data = await response.json();
      setTenant(data);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching tenant:', err);
      // Mock data
      setTenant({
        tenant_id: tenantId,
        name: 'Mock Corp',
        email: 'admin@mockcorp.com',
        plan: 'enterprise',
        is_active: true,
        created_at: new Date().toISOString()
      });
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchStats = useCallback(async (tenantId) => {
    try {
      const response = await fetch(`/api/admin/tenants/${tenantId}/stats`);
      if (!response.ok) throw new Error('Failed to fetch stats');
      const data = await response.json();
      setStats(data);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching tenant stats:', err);
    }
  }, []);

  const login = useCallback(async (email, password) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
      
      if (!response.ok) throw new Error('Login failed');
      const data = await response.json();
      setTenant(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Login error:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const register = useCallback(async (name, email, password, plan = 'starter') => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, plan })
      });
      
      if (!response.ok) throw new Error('Registration failed');
      const data = await response.json();
      setTenant(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Registration error:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return {
    tenant,
    stats,
    loading,
    error,
    fetchTenant,
    fetchStats,
    login,
    register
  };
};
