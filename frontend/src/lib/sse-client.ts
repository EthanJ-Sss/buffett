export interface SSECallbacks {
  onChunk: (content: string) => void;
  onSources: (sources: any[]) => void;
  onMetadata: (metadata: any) => void;
  onError: (error: string) => void;
  onDone: () => void;
}

export async function sendChatMessage(
  message: string,
  persona: string,
  conversationId: string | null,
  callbacks: SSECallbacks,
) {
  const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  try {
    const response = await fetch(`${API_BASE}/api/chat/message`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        persona,
        conversation_id: conversationId,
      }),
    });

    if (!response.ok) {
      callbacks.onError(`HTTP ${response.status}`);
      return;
    }

    const reader = response.body?.getReader();
    if (!reader) return;

    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const data = line.slice(6);

        if (data === "[DONE]") {
          callbacks.onDone();
          return;
        }

        try {
          const parsed = JSON.parse(data);
          if (parsed.content) callbacks.onChunk(parsed.content);
          if (parsed.sources) callbacks.onSources(parsed.sources);
          if (parsed.metadata) callbacks.onMetadata(parsed.metadata);
          if (parsed.error) callbacks.onError(parsed.error);
        } catch {
          // ignore parse errors
        }
      }
    }
  } catch (error) {
    callbacks.onError(error instanceof Error ? error.message : "Network error");
  }
}
