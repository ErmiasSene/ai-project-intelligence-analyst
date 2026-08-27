const BASE = '/api';

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`HTTP ${res.status}: ${text}`);
  }
  return res.json();
}

export const api = {
  listProjects: (status) => request(`/projects/${status ? `?status=${status}` : ''}`),
  getProject: (id) => request(`/projects/${id}`),
  getFinancials: (id) => request(`/projects/${id}/financials`),
  analyzeProject: (id) => request(`/projects/${id}/ai-analysis`, { method: 'POST' }),
  chat: (message, history = []) =>
    request('/chat/', {
      method: 'POST',
      body: JSON.stringify({ message, history }),
    }),
  uploadDocument: async (file) => {
    const form = new FormData();
    form.append('file', file);
    const res = await fetch(`${BASE}/documents/upload`, { method: 'POST', body: form });
    if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
    return res.json();
  },
};