const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit,
  timeoutMs: number = 180_000,
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const method = options?.method || "GET";
  const t0 = performance.now();

  console.group(`%c[API] ${method} ${endpoint}`, "color: #4A90D9; font-weight: bold");
  console.log("URL:", url);
  console.log("Timeout:", `${(timeoutMs / 1000).toFixed(0)}s`);
  if (options?.body) {
    try { console.log("Body:", JSON.parse(options.body as string)); } catch { console.log("Body:", options.body); }
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => {
    controller.abort();
    console.error(`%c⏱ 请求超时 (${(timeoutMs / 1000).toFixed(0)}s)`, "color: #E74C3C; font-weight: bold");
  }, timeoutMs);

  let response: Response;
  try {
    response = await fetch(url, {
      ...options,
      headers: { "Content-Type": "application/json", ...options?.headers },
      signal: controller.signal,
    });
  } catch (networkErr: any) {
    clearTimeout(timeoutId);
    const elapsed = (performance.now() - t0).toFixed(0);
    if (networkErr.name === "AbortError") {
      console.error(`%c✗ 请求超时 after ${elapsed}ms`, "color: #E74C3C; font-weight: bold");
      console.groupEnd();
      throw new Error(`请求超时 (${(timeoutMs / 1000).toFixed(0)}s): ${endpoint}`);
    }
    console.error(`Network error after ${elapsed}ms:`, networkErr);
    console.groupEnd();
    throw networkErr;
  }
  clearTimeout(timeoutId);

  const elapsed = (performance.now() - t0).toFixed(0);

  if (!response.ok) {
    let errorBody = "";
    try { errorBody = await response.text(); } catch {}
    console.error(`%c✗ ${response.status} ${response.statusText} (${elapsed}ms)`, "color: #E74C3C; font-weight: bold");
    if (errorBody) console.error("Response body:", errorBody);
    console.groupEnd();
    throw new Error(`API Error: ${response.status} ${response.statusText} — ${errorBody}`);
  }

  const data = await response.json() as T;
  const jsonStr = JSON.stringify(data);
  const sizeKB = (new Blob([jsonStr]).size / 1024).toFixed(1);
  console.log(`%c✓ 200 OK (${elapsed}ms, ${sizeKB}KB)`, "color: #27AE60; font-weight: bold");
  console.log("Response:", data);
  console.groupEnd();

  return data;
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
  analyze: (ticker: string, manualData?: Record<string, any>, uploadedData?: Record<string, any>) =>
    fetchAPI<any>("/api/analysis/analyze", {
      method: "POST",
      body: JSON.stringify({
        ticker,
        manual_data: manualData,
        uploaded_data: uploadedData || undefined,
      }),
    }, 180_000),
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
  getHistoricalMetrics: (ticker: string) =>
    fetchAPI<any>(`/api/financial/historical-metrics/${ticker}`),
};
