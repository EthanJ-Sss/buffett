const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

export const knowledgeAPI = {
  getTopics: () => fetchAPI<any>("/api/knowledge/topics"),
  getTopicDetail: (id: string) =>
    fetchAPI<any>(`/api/knowledge/topics/${id}`),
  search: (query: string) =>
    fetchAPI<any>(`/api/knowledge/search?q=${encodeURIComponent(query)}`),
  getQuotes: (topic?: string) =>
    fetchAPI<any>(
      `/api/knowledge/quotes${topic ? `?topic=${topic}` : ""}`
    ),
  getCases: (author?: string) =>
    fetchAPI<any>(
      `/api/knowledge/cases${author ? `?author=${author}` : ""}`
    ),
  getCaseDetail: (id: string) =>
    fetchAPI<any>(`/api/knowledge/cases/${id}`),
  getTimeline: () => fetchAPI<any>("/api/knowledge/timeline"),
  getMentalModels: () =>
    fetchAPI<any>("/api/knowledge/mental-models"),
  getMentalModelDetail: (id: string) =>
    fetchAPI<any>(`/api/knowledge/mental-models/${id}`),
};

export const analysisAPI = {
  search: (query: string) =>
    fetchAPI<{ results: any[] }>(`/api/analysis/search?q=${encodeURIComponent(query)}`),
  analyze: (ticker: string, manualData?: Record<string, any>) =>
    fetchAPI<any>("/api/analysis/analyze", {
      method: "POST",
      body: JSON.stringify({ ticker, manual_data: manualData }),
    }),
  getReport: (id: string) =>
    fetchAPI<any>(`/api/analysis/report/${id}`),
  getHistory: () =>
    fetchAPI<{ reports: any[] }>("/api/analysis/history"),
};

export const financialAPI = {
  getQuote: (ticker: string) =>
    fetchAPI<any>(`/api/financial/quote/${ticker}`),
  getHistory: (ticker: string, period?: string) =>
    fetchAPI<any>(`/api/financial/history/${ticker}?period=${period || "10y"}`),
};
