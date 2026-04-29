import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  sendChatMessage,
  addUserMessage,
  clearChat,
  fetchNewSession,
} from '../../store/slices/agentSlice';
import { prefillFromChat } from '../../store/slices/interactionSlice';

const STARTER_PROMPTS = [
  'Met Dr. Sharma today, discussed OncoBoost efficacy...',
  'Brief call with Dr. Kumar about CardioShield OD formulation...',
  'What are the follow-up actions from my last interaction?',
];

export default function AIChatPanel() {
  const dispatch = useDispatch();
  const { messages, status, sessionId, toolUsed, extractedData } = useSelector((s) => s.agent);
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);
  const isLoading = status === 'loading';

  // Initialize session on mount
  useEffect(() => {
    if (!sessionId) dispatch(fetchNewSession());
  }, [sessionId, dispatch]);

  // Welcome message
  useEffect(() => {
    if (messages.length === 0) {
      // No welcome message stored in redux — render locally
    }
  }, [messages]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px';
    }
  }, [input]);

  // Prefill form when agent extracts data
  useEffect(() => {
    if (extractedData && Object.keys(extractedData).length > 0) {
      dispatch(prefillFromChat(extractedData));
    }
  }, [extractedData, dispatch]);

  const handleSend = async () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;

    dispatch(addUserMessage(trimmed));
    setInput('');

    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    await dispatch(sendChatMessage({
      sessionId: sessionId || 'default-session',
      message: trimmed,
      history,
    }));
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleStarterClick = (prompt) => {
    setInput(prompt);
    textareaRef.current?.focus();
  };

  const handleNewChat = () => {
    dispatch(clearChat());
    dispatch(fetchNewSession());
  };

  // Render tool used badge
  const renderToolBadge = (toolName) => {
    if (!toolName) return null;
    const labels = {
      log_interaction: '🔧 log_interaction',
      edit_interaction: '✏️ edit_interaction',
      get_hcp_history: '📋 get_hcp_history',
      suggest_followups: '💡 suggest_followups',
      analyze_sentiment: '🎯 analyze_sentiment',
    };
    return (
      <div className="tool-chip">
        {labels[toolName] || `🔧 ${toolName}`}
      </div>
    );
  };

  return (
    <div className="chat-panel">
      <div className="card">
        {/* Header */}
        <div className="card-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="ai-badge">
              <span className="dot" />
              AI Assistant
            </span>
            <span style={{ fontSize: 12, color: '#64748B' }}>Log interaction via chat</span>
          </div>
          <button
            className="btn btn-ghost btn-sm"
            onClick={handleNewChat}
            title="Start new conversation"
          >
            ↺ New
          </button>
        </div>

        {/* Messages */}
        <div className="chat-messages">
          {/* Welcome message */}
          {messages.length === 0 && (
            <div className="chat-message assistant">
              <p style={{ marginBottom: 8 }}>
                👋 Hi! I'm your AI CRM assistant. You can:
              </p>
              <ul style={{ paddingLeft: 16, fontSize: 12, color: '#64748B', lineHeight: 2 }}>
                <li>Describe an interaction and I'll log it</li>
                <li>Ask to edit a previous interaction</li>
                <li>Request follow-up suggestions</li>
                <li>Ask about an HCP's history</li>
              </ul>
              <div style={{ marginTop: 12 }}>
                <div style={{ fontSize: 11, color: '#94A3B8', marginBottom: 6 }}>Try an example:</div>
                {STARTER_PROMPTS.map((p, i) => (
                  <div
                    key={i}
                    onClick={() => handleStarterClick(p)}
                    style={{
                      padding: '5px 10px',
                      background: '#F1F5F9',
                      borderRadius: 8,
                      fontSize: 11,
                      cursor: 'pointer',
                      marginBottom: 4,
                      color: '#334155',
                      transition: 'background 0.1s',
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.background = '#E2E8F0'}
                    onMouseLeave={(e) => e.currentTarget.style.background = '#F1F5F9'}
                  >
                    {p}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Conversation */}
          {messages.map((msg, i) => (
            <div key={i}>
              {msg.role === 'assistant' && i > 0 && toolUsed && i === messages.length - 1 && (
                renderToolBadge(toolUsed)
              )}
              <div className={`chat-message ${msg.role}`}>
                {msg.content}
              </div>
            </div>
          ))}

          {/* Typing indicator */}
          {isLoading && (
            <div className="chat-message assistant typing">
              <div className="typing-dot" />
              <div className="typing-dot" />
              <div className="typing-dot" />
            </div>
          )}

          {/* Prefill notice */}
          {extractedData && extractedData.hcp_name && messages.length > 0 && (
            <div style={{
              padding: '8px 12px',
              background: '#F0FDF4',
              border: '1px solid #BBF7D0',
              borderRadius: 8,
              fontSize: 12,
              color: '#166534',
              display: 'flex',
              alignItems: 'center',
              gap: 6,
            }}>
              ✅ Form auto-filled from this conversation
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="chat-input-row">
          <textarea
            ref={textareaRef}
            className="chat-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder='Describe interaction... (e.g., "Met Dr. Smith, discussed...")'
            rows={1}
          />
          <button
            className="chat-send-btn"
            onClick={handleSend}
            disabled={isLoading || !input.trim()}
          >
            {isLoading ? '⏳' : '↑ Log'}
          </button>
        </div>
      </div>
    </div>
  );
}
