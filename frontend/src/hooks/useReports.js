/**
 * PHANTOM MIND v4.0 - useReports Hook
 * Custom React hook for report generation and management
 */

import { useState, useEffect, useCallback } from 'react';

export const useReports = () => {
  const [reports, setReports] = useState([]);
  const [currentReport, setCurrentReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchReports = useCallback(async (tenantId = null, sessionId = null) => {
    setLoading(true);
    setError(null);
    
    try {
      let url = '/api/reports/list';
      const params = new URLSearchParams();
      if (tenantId) params.append('tenant_id', tenantId);
      if (sessionId) params.append('session_id', sessionId);
      if (params.toString()) url += `?${params.toString()}`;

      const response = await fetch(url);
      if (!response.ok) throw new Error('Failed to fetch reports');
      const data = await response.json();
      setReports(data);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching reports:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  const generateReport = useCallback(async (sessionId, tenantId) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/reports/generate/${sessionId}?tenant_id=${tenantId}`, {
        method: 'POST'
      });
      
      if (!response.ok) throw new Error('Failed to generate report');
      const data = await response.json();
      setCurrentReport(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error generating report:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchReport = useCallback(async (reportId) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/reports/${reportId}`);
      if (!response.ok) throw new Error('Failed to fetch report');
      const data = await response.json();
      setCurrentReport(data);
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching report:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const downloadPDF = useCallback(async (reportId) => {
    try {
      const response = await fetch(`/api/reports/${reportId}/pdf`);
      if (!response.ok) throw new Error('Failed to download PDF');
      
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `phantom_mind_report_${reportId}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
      
      return true;
    } catch (err) {
      setError(err.message);
      console.error('Error downloading PDF:', err);
      return false;
    }
  }, []);

  const fetchRemediationPlan = useCallback(async (reportId) => {
    try {
      const response = await fetch(`/api/reports/${reportId}/remediation`);
      if (!response.ok) throw new Error('Failed to fetch remediation plan');
      const data = await response.json();
      return data;
    } catch (err) {
      setError(err.message);
      console.error('Error fetching remediation plan:', err);
      return null;
    }
  }, []);

  return {
    reports,
    currentReport,
    loading,
    error,
    fetchReports,
    generateReport,
    fetchReport,
    downloadPDF,
    fetchRemediationPlan
  };
};
