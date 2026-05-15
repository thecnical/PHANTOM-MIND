/**
 * PHANTOM MIND v4.0 - Admin Dashboard
 * Admin panel for tenant management
 */

import React, { useState, useEffect } from 'react';
import { Users, Activity, Ban, CheckCircle, Trash2 } from 'lucide-react';

const AdminDashboard = () => {
  const [tenants, setTenants] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchTenants();
  }, []);

  const fetchTenants = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/admin/tenants');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      setTenants(data);
    } catch (err) {
      console.error('Error fetching tenants:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSuspend = async (tenantId) => {
    try {
      await fetch(`/api/admin/tenants/${tenantId}/suspend`, { method: 'POST' });
      fetchTenants();
    } catch (err) {
      console.error('Error suspending tenant:', err);
    }
  };

  const handleActivate = async (tenantId) => {
    try {
      await fetch(`/api/admin/tenants/${tenantId}/activate`, { method: 'POST' });
      fetchTenants();
    } catch (err) {
      console.error('Error activating tenant:', err);
    }
  };

  const handleDelete = async (tenantId) => {
    if (window.confirm('Are you sure you want to delete this tenant?')) {
      try {
        await fetch(`/api/admin/tenants/${tenantId}`, { method: 'DELETE' });
        fetchTenants();
      } catch (err) {
        console.error('Error deleting tenant:', err);
      }
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          <Users className="w-5 h-5" />
          Admin Dashboard
        </h3>
        <span className="text-gray-400 text-sm">{tenants.length} tenants</span>
      </div>

      {loading ? (
        <div className="text-gray-400 text-center py-8">Loading...</div>
      ) : error ? (
        <div className="text-red-400 text-center py-8">
          Error loading tenants: {error}
        </div>
      ) : tenants.length === 0 ? (
        <div className="text-gray-400 text-center py-8">No tenants found</div>
      ) : (
        <div className="space-y-2">
          {tenants.map((tenant) => (
            <div key={tenant.tenant_id} className="bg-gray-800 rounded p-3">
              <div className="flex justify-between items-start">
                <div>
                  <div className="text-white font-bold">{tenant.name}</div>
                  <div className="text-gray-400 text-sm">{tenant.email}</div>
                  <div className="flex items-center gap-2 mt-1">
                    <span className={`text-xs px-2 py-1 rounded ${
                      tenant.plan === 'enterprise' ? 'bg-purple-600 text-white' :
                      tenant.plan === 'pro' ? 'bg-blue-600 text-white' :
                      'bg-gray-600 text-white'
                    }`}>
                      {tenant.plan}
                    </span>
                    {tenant.is_active ? (
                      <span className="text-green-400 text-xs flex items-center gap-1">
                        <CheckCircle className="w-3 h-3" /> Active
                      </span>
                    ) : (
                      <span className="text-red-400 text-xs flex items-center gap-1">
                        <Ban className="w-3 h-3" /> Suspended
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex gap-2">
                  {tenant.is_active ? (
                    <button
                      onClick={() => handleSuspend(tenant.tenant_id)}
                      className="bg-red-600 hover:bg-red-700 text-white p-2 rounded"
                      title="Suspend"
                    >
                      <Ban className="w-4 h-4" />
                    </button>
                  ) : (
                    <button
                      onClick={() => handleActivate(tenant.tenant_id)}
                      className="bg-green-600 hover:bg-green-700 text-white p-2 rounded"
                      title="Activate"
                    >
                      <CheckCircle className="w-4 h-4" />
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(tenant.tenant_id)}
                    className="bg-gray-700 hover:bg-gray-600 text-white p-2 rounded"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
              <div className="text-gray-500 text-xs mt-2">
                Last active: {new Date(tenant.last_active).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AdminDashboard;
