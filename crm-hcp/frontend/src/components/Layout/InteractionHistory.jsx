import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions } from '../../store/slices/interactionSlice';
import { format } from 'date-fns';

function SentimentDot({ sentiment }) {
  const colors = { positive: '#10B981', neutral: '#F59E0B', negative: '#EF4444' };
  return (
    <span style={{
      display: 'inline-block', width: 8, height: 8,
      borderRadius: '50%', background: colors[sentiment] || '#94A3B8',
    }} />
  );
}

export default function InteractionHistory() {
  const dispatch = useDispatch();
  const { list, status } = useSelector((s) => s.interaction);

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  if (status === 'loading' && list.length === 0) {
    return (
      <div className="card">
        <div className="card-header"><h2>Recent Interactions</h2></div>
        <div className="card-body">
          <div className="empty-state"><p>Loading interactions...</p></div>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <h2>Recent Interactions</h2>
        <span style={{ fontSize: 12, color: '#94A3B8' }}>{list.length} total</span>
      </div>
      <div className="card-body" style={{ padding: '12px 16px' }}>
        {list.length === 0 ? (
          <div className="empty-state">
            <p>No interactions logged yet.<br />Use the form or AI chat to get started.</p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {list.map((item) => (
              <div key={item.id} className="interaction-card">
                <div className="meta">
                  <SentimentDot sentiment={item.sentiment} />
                  <span className={`badge ${item.interaction_type}`}>{item.interaction_type}</span>
                  <span>{item.date ? format(new Date(item.date), 'dd MMM yyyy') : '—'}</span>
                  {item.hcp && <span style={{ fontWeight: 500, color: '#334155' }}>· {item.hcp.name}</span>}
                </div>
                <div style={{ fontSize: 13, color: '#334155', lineHeight: 1.5 }}>
                  {item.ai_summary || item.topics_discussed?.slice(0, 120) || 'No summary available'}
                  {(item.ai_summary?.length > 120 || item.topics_discussed?.length > 120) && '…'}
                </div>
                {item.ai_suggested_followups?.length > 0 && (
                  <div style={{ marginTop: 6, fontSize: 12, color: '#6D28D9' }}>
                    💡 {item.ai_suggested_followups[0]}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
