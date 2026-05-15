/**
 * PHANTOM MIND v5.0 - AI Assistant Chat
 * Chat interface for 3 specialized AI assistants using Claude API
 */

import React, { useState, useEffect } from 'react';
import { Send, Bot, MessageSquare, Shield, FileCheck } from 'lucide-react';

const AIAssistantChat = ({ tenantId }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [assistantType, setAssistantType] = useState('attack_planner');
  const [sessionId, setSessionId] = useState(null);

  useEffect(() => {
    if (tenantId) {
      startNewSession();
    }
  }, [tenantId]);

  const startNewSession = async () => {
    try {
      setMessages([]);
      setSessionId(null);
    } catch (err) {
      console.error('Error starting session:', err);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || !tenantId) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const response = await fetch('/api/assistant/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          assistant_type: assistantType,
          message: userMessage,
          tenant_id: tenantId,
          session_id: sessionId
        })
      });

      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      const data = await response.json();
      setSessionId(data.session_id);
      setMessages(prev => [...prev, { role: 'assistant', content: data.response }]);
    } catch (err) {
      console.error('Error sending message:', err);
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const getAssistantIcon = (type) => {
    switch (type) {
      case 'attack_planner':
        return <Bot className="w-5 h-5 text-purple-400" />;
      case 'defense_analyst':
        return <Shield className="w-5 h-5 text-green-400" />;
      case 'compliance_advisor':
        return <FileCheck className="w-5 h-5 text-blue-400" />;
      default:
        return <MessageSquare className="w-5 h-5 text-cyan-400" />;
    }
  };

  return (
    <div className="bg-gray-900 rounded-lg p-4 border border-cyan-500/30 flex flex-col h-96">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-cyan-400 font-bold flex items-center gap-2">
          {getAssistantIcon(assistantType)}
          AI Assistant
        </h3>
        <select
          value={assistantType}
          onChange={(e) => setAssistantType(e.target.value)}
          className="bg-gray-800 text-white text-sm px-3 py-1 rounded border border-cyan-500/30"
        >
          <option value="attack_planner">Attack Planner</option>
          <option value="defense_analyst">Defense Analyst</option>
          <option value="compliance_advisor">Compliance Advisor</option>
        </select>
      </div>

      <div className="flex-1 overflow-y-auto space-y-2 mb-4">
        {messages.length === 0 ? (
          <div className="text-gray-400 text-center py-8">
            Start a conversation with the AI assistant
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div
              key={idx}
              className={`p-2 rounded ${
                msg.role === 'user' ? 'bg-cyan-900/30 ml-8' : 'bg-gray-800 mr-8'
              }`}
            >
              <div className="text-xs text-gray-400 mb-1">
                {msg.role === 'user' ? 'You' : 'AI Assistant'}
              </div>
              <div className="text-white text-sm">{msg.content}</div>
            </div>
          ))
        )}
        {loading && (
          <div className="bg-gray-800 rounded p-2 mr-8">
            <div className="text-gray-400 text-sm">Thinking...</div>
          </div>
        )}
      </div>

      <div className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your message..."
          disabled={loading}
          className="flex-1 bg-gray-800 text-white px-3 py-2 rounded border border-cyan-500/30 focus:outline-none focus:border-cyan-500"
        />
        <button
          onClick={sendMessage}
          disabled={loading || !input.trim()}
          className="bg-cyan-600 hover:bg-cyan-700 disabled:bg-gray-600 text-white p-2 rounded"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};

export default AIAssistantChat;
