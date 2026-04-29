import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { searchHCPs, selectHCP, clearSearch } from '../../store/slices/hcpSlice';
import { updateFormField } from '../../store/slices/interactionSlice';

export default function HCPSelector() {
  const dispatch = useDispatch();
  const { searchResults, selected } = useSelector((s) => s.hcp);
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (query.length >= 2) {
      dispatch(searchHCPs(query));
      setOpen(true);
    } else {
      dispatch(clearSearch());
      setOpen(false);
    }
  }, [query, dispatch]);

  useEffect(() => {
    const handleClick = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const handleSelect = (hcp) => {
    dispatch(selectHCP(hcp));
    dispatch(updateFormField({ field: 'hcp_id', value: hcp.id }));
    setQuery(hcp.name);
    setOpen(false);
  };

  const handleClear = () => {
    dispatch(selectHCP(null));
    dispatch(updateFormField({ field: 'hcp_id', value: null }));
    setQuery('');
  };

  return (
    <div className="form-group full-width" ref={ref} style={{ position: 'relative' }}>
      <label className="form-label">HCP Name *</label>
      <div style={{ position: 'relative' }}>
        <input
          className="form-input"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search or select HCP..."
          onFocus={() => query.length >= 2 && setOpen(true)}
        />
        {selected && (
          <button
            onClick={handleClear}
            style={{
              position: 'absolute', right: 8, top: '50%', transform: 'translateY(-50%)',
              background: 'none', border: 'none', cursor: 'pointer', color: '#94A3B8', fontSize: 16
            }}
          >×</button>
        )}
      </div>

      {selected && (
        <div style={{
          marginTop: 6, padding: '8px 12px',
          background: '#EFF6FF', borderRadius: 8,
          border: '1px solid #BFDBFE',
          fontSize: 12, color: '#1D4ED8',
          display: 'flex', gap: 12
        }}>
          <span style={{ fontWeight: 600 }}>{selected.name}</span>
          <span>{selected.specialty}</span>
          <span>{selected.institution}</span>
        </div>
      )}

      {open && searchResults.length > 0 && (
        <div style={{
          position: 'absolute', top: '100%', left: 0, right: 0,
          background: 'white', border: '1px solid #E2E8F0',
          borderRadius: 8, boxShadow: '0 8px 24px rgba(0,0,0,0.12)',
          zIndex: 50, marginTop: 4, overflow: 'hidden',
        }}>
          {searchResults.map((hcp) => (
            <div
              key={hcp.id}
              onClick={() => handleSelect(hcp)}
              style={{
                padding: '10px 14px', cursor: 'pointer',
                borderBottom: '1px solid #F1F5F9',
                transition: 'background 0.1s',
              }}
              onMouseEnter={(e) => e.currentTarget.style.background = '#F8FAFC'}
              onMouseLeave={(e) => e.currentTarget.style.background = 'white'}
            >
              <div style={{ fontWeight: 500, fontSize: 13 }}>{hcp.name}</div>
              <div style={{ fontSize: 12, color: '#64748B', marginTop: 2 }}>
                {hcp.specialty} · {hcp.institution}
              </div>
            </div>
          ))}
        </div>
      )}

      {open && query.length >= 2 && searchResults.length === 0 && (
        <div style={{
          position: 'absolute', top: '100%', left: 0, right: 0,
          background: 'white', border: '1px solid #E2E8F0',
          borderRadius: 8, padding: '14px',
          zIndex: 50, marginTop: 4, fontSize: 13, color: '#94A3B8'
        }}>
          No HCPs found for "{query}"
        </div>
      )}
    </div>
  );
}
