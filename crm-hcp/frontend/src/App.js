import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import LogInteractionForm from './components/Form/LogInteractionForm';
import AIChatPanel from './components/Chat/AIChatPanel';
import InteractionHistory from './components/Layout/InteractionHistory';
import Toast from './components/Common/Toast';
import { clearSaveSuccess } from './store/slices/interactionSlice';
import { fetchHCPs } from './store/slices/hcpSlice';
import './styles/main.css';

export default function App() {
  const dispatch = useDispatch();
  const { saveSuccess } = useSelector((s) => s.interaction);
  const [activeTab, setActiveTab] = useState('log'); // 'log' | 'history'

  useEffect(() => {
    dispatch(fetchHCPs());
  }, [dispatch]);

  const handleSaveSuccess = () => {
    // Switch to history after saving
    setTimeout(() => setActiveTab('history'), 800);
  };

  return (
    <div className="app-shell">
      {/* Top Bar */}
      <header className="top-bar">
        <div className="logo">
          <span className="logo-dot" />
          LifeScience CRM
        </div>
        <span className="page-title">HCP Module</span>
        <div style={{ flex: 1 }} />
        <nav style={{ display: 'flex', gap: 4 }}>
          {['log', 'history'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              style={{
                padding: '5px 14px',
                borderRadius: 6,
                border: 'none',
                background: activeTab === tab ? '#EFF6FF' : 'transparent',
                color: activeTab === tab ? '#2563EB' : '#64748B',
                fontWeight: activeTab === tab ? 600 : 400,
                fontSize: 13,
                cursor: 'pointer',
                fontFamily: 'inherit',
                transition: 'all 0.15s',
              }}
            >
              {tab === 'log' ? '+ Log Interaction' : '📋 History'}
            </button>
          ))}
        </nav>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {activeTab === 'log' && (
          <div className="log-screen">
            {/* Left: Structured Form */}
            <div>
              <LogInteractionForm onSuccess={handleSaveSuccess} />
            </div>
            {/* Right: AI Chat */}
            <AIChatPanel />
          </div>
        )}

        {activeTab === 'history' && (
          <div style={{ maxWidth: 820, margin: '0 auto' }}>
            <InteractionHistory />
          </div>
        )}
      </main>

      {/* Success Toast */}
      {saveSuccess && (
        <Toast
          message="Interaction logged successfully!"
          type="success"
          onClose={() => dispatch(clearSaveSuccess())}
        />
      )}
    </div>
  );
}
