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
