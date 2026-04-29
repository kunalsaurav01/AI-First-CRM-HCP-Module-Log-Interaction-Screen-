import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/client';

// ─── Async Thunks ────────────────────────────────────────────────────────────

export const sendChatMessage = createAsyncThunk(
  'agent/sendMessage',
  async ({ sessionId, message, history }, { rejectWithValue }) => {
    try {
      const res = await api.post('/agent/chat', {
        session_id: sessionId,
        message,
        conversation_history: history,
      });
      return res.data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Agent error');
    }
  }
);

export const fetchNewSession = createAsyncThunk(
  'agent/newSession',
  async () => {
    const res = await api.get('/agent/new-session');
    return res.data.session_id;
  }
);

// ─── Slice ────────────────────────────────────────────────────────────────────

const agentSlice = createSlice({
  name: 'agent',
  initialState: {
    sessionId: null,
    messages: [],           // { role: 'user'|'assistant', content: string }
    extractedData: null,
    toolUsed: null,
    interactionSaved: false,
    interactionId: null,
    status: 'idle',
    error: null,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload });
    },
    clearChat: (state) => {
      state.messages = [];
      state.extractedData = null;
      state.toolUsed = null;
      state.interactionSaved = false;
      state.interactionId = null;
      state.error = null;
    },
    setSessionId: (state, action) => {
      state.sessionId = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = 'loading';
        state.error = null;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'idle';
        const { response, extracted_data, tool_used, interaction_saved, interaction_id } = action.payload;
        state.messages.push({ role: 'assistant', content: response });
        if (extracted_data) state.extractedData = extracted_data;
        if (tool_used) state.toolUsed = tool_used;
        state.interactionSaved = interaction_saved;
        if (interaction_id) state.interactionId = interaction_id;
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.status = 'idle';
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: '⚠️ Sorry, I encountered an error. Please try again.',
        });
      })
      .addCase(fetchNewSession.fulfilled, (state, action) => {
        state.sessionId = action.payload;
      });
  },
});

export const { addUserMessage, clearChat, setSessionId } = agentSlice.actions;
export default agentSlice.reducer;
