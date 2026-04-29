import React, { useState } from 'react';

export default function TagInput({ tags = [], onChange, placeholder = 'Add item and press Enter...' }) {
  const [inputVal, setInputVal] = useState('');

  const addTag = (val) => {
    const trimmed = val.trim();
    if (trimmed && !tags.includes(trimmed)) {
      onChange([...tags, trimmed]);
    }
    setInputVal('');
  };

  const removeTag = (index) => {
    onChange(tags.filter((_, i) => i !== index));
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      addTag(inputVal);
    } else if (e.key === 'Backspace' && !inputVal && tags.length > 0) {
      removeTag(tags.length - 1);
    }
  };

  return (
    <div className="tag-list" onClick={() => document.getElementById('tag-input-field')?.focus()}>
      {tags.map((tag, i) => (
        <span key={i} className="tag">
          {tag}
          <button onClick={() => removeTag(i)} title="Remove">×</button>
        </span>
      ))}
      <input
        id="tag-input-field"
        className="tag-input"
        value={inputVal}
        onChange={(e) => setInputVal(e.target.value)}
        onKeyDown={handleKeyDown}
        onBlur={() => inputVal && addTag(inputVal)}
        placeholder={tags.length === 0 ? placeholder : ''}
      />
    </div>
  );
}
