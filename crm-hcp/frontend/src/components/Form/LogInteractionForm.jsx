import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { updateFormField, createInteraction, resetForm } from '../../store/slices/interactionSlice';
import HCPSelector from './HCPSelector';
import TagInput from './TagInput';

const INTERACTION_TYPES = ['meeting', 'call', 'email', 'conference', 'virtual'];

const SENTIMENT_OPTIONS = [
  { value: 'positive', label: '😊 Positive', className: 'positive' },
  { value: 'neutral',  label: '😐 Neutral',  className: 'neutral' },
  { value: 'negative', label: '😟 Negative', className: 'negative' },
];

export default function LogInteractionForm({ onSuccess }) {
  const dispatch = useDispatch();
  const { formData, aiSuggestions, aiSummary, status, error } = useSelector((s) => s.interaction);
  const isLoading = status === 'loading';

  const handleChange = (field) => (e) => {
    dispatch(updateFormField({ field, value: e.target.value }));
  };

  const handleTagChange = (field) => (tags) => {
    dispatch(updateFormField({ field, value: tags }));
  };

  const handleSubmit = async () => {
    if (!formData.hcp_id) {
      alert('Please select an HCP first.');
      return;
    }

    const payload = {
      ...formData,
      ai_summary: aiSummary || undefined,
      ai_suggested_followups: aiSuggestions,
    };

    const result = await dispatch(createInteraction(payload));
    if (createInteraction.fulfilled.match(result)) {
      onSuccess?.();
    }
  };

  const handleReset = () => dispatch(resetForm());

  return (
    <div>
      {/* ── Header ─────────────────────────────────────────────────── */}
      <div style={{ marginBottom: 20 }}>
        <h1 style={{ fontSize: 18, fontWeight: 700, color: '#0F172A' }}>Log HCP Interaction</h1>
        <p style={{ fontSize: 13, color: '#64748B', marginTop: 3 }}>
          Complete the form below or use the AI assistant on the right →
        </p>
      </div>

      {/* ── Section: Interaction Details ───────────────────────────── */}
      <div className="card" style={{ marginBottom: 16 }}>
        <div className="card-header">
          <h2>Interaction Details</h2>
        </div>
        <div className="card-body">
          <div className="form-grid">
            {/* HCP Selector */}
            <HCPSelector />

            {/* Interaction Type */}
            <div className="form-group">
              <label className="form-label">Interaction Type</label>
              <select
                className="form-select"
                value={formData.interaction_type}
                onChange={handleChange('interaction_type')}
              >
                {INTERACTION_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t.charAt(0).toUpperCase() + t.slice(1)}
                  </option>
                ))}
              </select>
            </div>

            {/* Date */}
            <div className="form-group">
              <label className="form-label">Date</label>
              <input
                type="date"
                className="form-input"
                value={formData.date ? formData.date.split('T')[0] : ''}
                onChange={(e) =>
                  dispatch(updateFormField({ field: 'date', value: new Date(e.target.value).toISOString() }))
                }
              />
            </div>

            {/* Time */}
            <div className="form-group">
              <label className="form-label">Time</label>
              <input
                type="time"
                className="form-input"
                defaultValue={new Date().toTimeString().slice(0, 5)}
              />
            </div>

            {/* Attendees */}
            <div className="form-group full-width">
              <label className="form-label">Attendees</label>
              <TagInput
                tags={formData.attendees}
                onChange={handleTagChange('attendees')}
                placeholder="Enter names or search..."
              />
            </div>

            {/* Topics Discussed */}
            <div className="form-group full-width">
              <label className="form-label">Topics Discussed</label>
              <textarea
                className="form-textarea"
                value={formData.topics_discussed}
                onChange={handleChange('topics_discussed')}
                placeholder="Enter key discussion points..."
                rows={3}
              />
              {/* Voice Note Button */}
              <button className="voice-note-btn" style={{ marginTop: 6 }}>
                🎙️ Summarize from Voice Note (Requires Consent)
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* ── Section: Materials & Samples ───────────────────────────── */}
      <div className="card" style={{ marginBottom: 16 }}>
        <div className="card-header">
          <h2>Materials & Samples</h2>
        </div>
        <div className="card-body">
          <div className="form-grid">
            <div className="form-group">
              <label className="form-label">Materials Shared</label>
              <TagInput
                tags={formData.materials_shared.map((m) =>
                  typeof m === 'string' ? m : m.name
                )}
                onChange={(tags) =>
                  dispatch(updateFormField({ field: 'materials_shared', value: tags }))
                }
                placeholder="Search/Add material..."
              />
            </div>

            <div className="form-group">
              <label className="form-label">Samples Distributed</label>
              <TagInput
                tags={formData.samples_distributed.map((s) =>
                  typeof s === 'string' ? s : s.product || s
                )}
                onChange={(tags) =>
                  dispatch(updateFormField({ field: 'samples_distributed', value: tags }))
                }
                placeholder="Add sample..."
              />
            </div>
          </div>
        </div>
      </div>

      {/* ── Section: Sentiment & Outcomes ──────────────────────────── */}
      <div className="card" style={{ marginBottom: 16 }}>
        <div className="card-header">
          <h2>Outcomes & Follow-up</h2>
        </div>
        <div className="card-body">
          <div className="form-grid">
            {/* Sentiment */}
            <div className="form-group full-width">
              <label className="form-label">Observed / Inferred HCP Sentiment</label>
              <div className="sentiment-selector">
                {SENTIMENT_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    className={`sentiment-btn ${opt.className} ${formData.sentiment === opt.value ? 'active' : ''}`}
                    onClick={() => dispatch(updateFormField({ field: 'sentiment', value: opt.value }))}
                    type="button"
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Outcomes */}
            <div className="form-group full-width">
              <label className="form-label">Outcomes</label>
              <textarea
                className="form-textarea"
                value={formData.outcomes}
                onChange={handleChange('outcomes')}
                placeholder="Key outcomes or agreements..."
                rows={2}
              />
            </div>

            {/* Follow-up Actions */}
            <div className="form-group full-width">
              <label className="form-label">Follow-up Actions</label>
              <textarea
                className="form-textarea"
                value={formData.follow_up_actions}
                onChange={handleChange('follow_up_actions')}
                placeholder="Enter next steps or tasks..."
                rows={2}
              />
            </div>
          </div>

          {/* AI Suggestions */}
          {aiSuggestions.length > 0 && (
            <div className="ai-suggestions">
              <div className="ai-suggestions-header">
                <span>✨</span> AI Suggested Follow-ups
              </div>
              {aiSuggestions.map((s, i) => (
                <div key={i} className="ai-suggestion-item">{s}</div>
              ))}
            </div>
          )}

          {/* AI Summary */}
          {aiSummary && (
            <div style={{ marginTop: 12 }}>
              <label className="form-label">AI Summary</label>
              <div className="ai-summary-box">{aiSummary}</div>
            </div>
          )}
        </div>
      </div>

      {/* ── Error ────────────────────────────────────────────────────── */}
      {error && (
        <div style={{
          padding: '10px 14px', marginBottom: 12,
          background: '#FEE2E2', border: '1px solid #FECACA',
          borderRadius: 8, fontSize: 13, color: '#991B1B'
        }}>
          ⚠️ {error}
        </div>
      )}

      {/* ── Actions ─────────────────────────────────────────────────── */}
      <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
        <button className="btn btn-secondary" onClick={handleReset} disabled={isLoading}>
          Reset
        </button>
        <button className="btn btn-primary" onClick={handleSubmit} disabled={isLoading}>
          {isLoading ? '⏳ Saving...' : '✓ Log Interaction'}
        </button>
      </div>
    </div>
  );
}
