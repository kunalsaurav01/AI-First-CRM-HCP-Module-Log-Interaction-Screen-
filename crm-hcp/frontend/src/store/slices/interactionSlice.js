import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/client';

// ─── Async Thunks ────────────────────────────────────────────────────────────

export const fetchInteractions = createAsyncThunk(
  'interaction/fetchAll',
  async (hcpId = null) => {
    const params = hcpId ? { hcp_id: hcpId } : {};
    const res = await api.get('/interactions/', { params });
    return res.data;
  }
);

export const createInteraction = createAsyncThunk(
  'interaction/create',
  async (interactionData, { rejectWithValue }) => {
    try {
      const res = await api.post('/interactions/', interactionData);
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to create interaction');
    }
  }
);

export const updateInteraction = createAsyncThunk(
  'interaction/update',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const res = await api.put(`/interactions/${id}`, data);
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to update interaction');
    }
  }
);

// ─── Slice ────────────────────────────────────────────────────────────────────

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    list: [],
    current: null,
    formData: {
      hcp_id: null,
      interaction_type: 'meeting',
      date: new Date().toISOString(),
      attendees: [],
      topics_discussed: '',
      sentiment: 'neutral',
      outcomes: '',
      follow_up_actions: '',
      materials_shared: [],
      samples_distributed: [],
    },
    aiSuggestions: [],
    aiSummary: '',
    status: 'idle',   // idle | loading | succeeded | failed
    error: null,
    saveSuccess: false,
  },
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.formData[field] = value;
    },
    setAiSuggestions: (state, action) => {
      state.aiSuggestions = action.payload;
    },
    setAiSummary: (state, action) => {
      state.aiSummary = action.payload;
    },
    prefillFromChat: (state, action) => {
      // Prefill the form from AI-extracted data after chat log
      const data = action.payload;
      if (data.interaction_type) state.formData.interaction_type = data.interaction_type;
      if (data.date) state.formData.date = data.date;
      if (data.topics_discussed) state.formData.topics_discussed = data.topics_discussed;
      if (data.sentiment) state.formData.sentiment = data.sentiment;
      if (data.outcomes) state.formData.outcomes = data.outcomes;
      if (data.follow_up_actions) state.formData.follow_up_actions = data.follow_up_actions;
      if (data.materials_shared) state.formData.materials_shared = data.materials_shared;
      if (data.samples_distributed) state.formData.samples_distributed = data.samples_distributed;
      if (data.ai_suggested_followups) state.aiSuggestions = data.ai_suggested_followups;
      if (data.ai_summary) state.aiSummary = data.ai_summary;
    },
    resetForm: (state) => {
      state.formData = {
        hcp_id: null,
        interaction_type: 'meeting',
        date: new Date().toISOString(),
        attendees: [],
        topics_discussed: '',
        sentiment: 'neutral',
        outcomes: '',
        follow_up_actions: '',
        materials_shared: [],
        samples_distributed: [],
      };
      state.aiSuggestions = [];
      state.aiSummary = '';
      state.saveSuccess = false;
      state.error = null;
    },
    clearSaveSuccess: (state) => {
      state.saveSuccess = false;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => { state.status = 'loading'; })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = 'succeeded';
        state.list = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.error.message;
      })
      .addCase(createInteraction.pending, (state) => { state.status = 'loading'; })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.status = 'succeeded';
        state.list.unshift(action.payload);
        state.current = action.payload;
        state.saveSuccess = true;
      })
      .addCase(createInteraction.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.payload;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.list.findIndex(i => i.id === action.payload.id);
        if (idx !== -1) state.list[idx] = action.payload;
        state.saveSuccess = true;
      });
  },
});

export const {
  updateFormField,
  setAiSuggestions,
  setAiSummary,
  prefillFromChat,
  resetForm,
  clearSaveSuccess,
} = interactionSlice.actions;

export default interactionSlice.reducer;
