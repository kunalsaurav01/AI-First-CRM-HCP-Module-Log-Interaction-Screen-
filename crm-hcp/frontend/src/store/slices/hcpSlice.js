import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/client';

export const fetchHCPs = createAsyncThunk('hcp/fetchAll', async () => {
  const res = await api.get('/hcps/');
  return res.data;
});

export const searchHCPs = createAsyncThunk('hcp/search', async (query) => {
  const res = await api.get('/hcps/search', { params: { q: query } });
  return res.data;
});

const hcpSlice = createSlice({
  name: 'hcp',
  initialState: {
    list: [],
    searchResults: [],
    selected: null,
    status: 'idle',
  },
  reducers: {
    selectHCP: (state, action) => {
      state.selected = action.payload;
    },
    clearSearch: (state) => {
      state.searchResults = [];
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.list = action.payload;
        state.status = 'succeeded';
      })
      .addCase(searchHCPs.fulfilled, (state, action) => {
        state.searchResults = action.payload;
      });
  },
});

export const { selectHCP, clearSearch } = hcpSlice.actions;
export default hcpSlice.reducer;
