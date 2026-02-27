"use client";

import ReactMarkdown from "react-markdown";
import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";

interface MessageBubbleProps {
  role: "user" | "assistant";
  content: string;
  persona?: "buffett" | "munger";
  references?: Array<{ entry_id: string; title: string; score: number }>;
  isStreaming?: boolean;
}

export function MessageBubble({
  role,
  content,
  persona,
  references,
  isStreaming,
}: MessageBubbleProps) {
  const isUser = role === "user";

  return (
    <div className={cn("flex gap-3 mb-4", isUser ? "justify-end" : "justify-start")}>
      {!isUser && (
        <div className="w-8 h-8 rounded-full bg-berkshire-blue text-white flex items-center justify-center text-xs font-bold shrink-0">
          {persona === "munger" ? "CM" : "WB"}
        </div>
      )}

      <div
        className={cn(
          "max-w-[80%] rounded-lg px-4 py-3",
          isUser
            ? "bg-berkshire-blue text-white"
            : "bg-card border shadow-sm",
        )}
      >
        {isUser ? (
          <p>{content}</p>
        ) : (
          <div className="prose prose-sm dark:prose-invert max-w-none">
            <ReactMarkdown>{content}</ReactMarkdown>
            {isStreaming && <span className="animate-pulse">▌</span>}
          </div>
        )}

        {references && references.length > 0 && (
          <div className="mt-3 pt-2 border-t flex flex-wrap gap-1">
            {references.map((ref) => (
              <Badge
                key={ref.entry_id}
                variant="secondary"
                className="text-xs cursor-pointer hover:bg-berkshire-gold/20"
              >
                📖 {ref.title}
              </Badge>
            ))}
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-full bg-muted flex items-center justify-center text-xs shrink-0">
          你
        </div>
      )}
    </div>
  );
}
