// Thin wrapper around fetch() for SkyRate's three endpoints.
const SkyRateAPI = {
  async predict(payload) {
    const res = await fetch(`${API_BASE}/api/satisfaction`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Request failed (${res.status})`);
    }
    return res.json();
  },

  async batchPredict(file, modelChoice = "rf") {
    const formData = new FormData();
    formData.append("file", file);
    const res = await fetch(`${API_BASE}/api/batch-predict?model_choice=${modelChoice}`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Request failed (${res.status})`);
    }
    return res.json();
  },

  async dashboardStats() {
    const res = await fetch(`${API_BASE}/api/dashboard-stats`);
    if (!res.ok) throw new Error(`Request failed (${res.status})`);
    return res.json();
  },
};
