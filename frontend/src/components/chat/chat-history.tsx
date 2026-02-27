"use client";

import { useEffect, useState } from "react";
import { MessageSquare, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";

interface Conversation {
  id: string;
  title: string;
  persona: string;
  updated_at: string;
}

interface ChatHistoryProps {
  selectedId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
}

export function ChatHistory({ selectedId, onSelect, onNewChat }: ChatHistoryProps) {
  const [conversations, setConversations] = useState<Conversation[]>([]);

  useEffect(() => {
    const fetchConversations = async () => {
      try {
        const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${API_BASE}/api/chat/conversations`);
        if (res.ok) {
          const data = await res.json();
          setConversations(data.conversations);
        }
      } catch (error) {
        console.error("Failed to fetch conversations:", error);
      }
    };

    fetchConversations();
  }, []); // In a real app, we'd want to refresh this list when a new chat starts

  return (
    <div className="flex flex-col h-full border-r bg-muted/10 w-64">
      <div className="p-4 border-b">
        <Button onClick={onNewChat} className="w-full justify-start gap-2" variant="outline">
          <MessageSquare className="h-4 w-4" />
          新对话
        </Button>
      </div>
      <ScrollArea className="flex-1">
        <div className="p-2 space-y-1">
          {conversations.map((conv) => (
            <button
              key={conv.id}
              onClick={() => onSelect(conv.id)}
              className={cn(
                "w-full text-left px-3 py-2 rounded-md text-sm transition-colors flex flex-col gap-1",
                selectedId === conv.id
                  ? "bg-accent text-accent-foreground"
                  : "hover:bg-accent/50 text-muted-foreground"
              )}
            >
              <span className="font-medium truncate">{conv.title || "新对话"}</span>
              <div className="flex justify-between items-center text-xs opacity-70">
                <span>{conv.persona === "buffett" ? "巴菲特" : "芒格"}</span>
                <span>{new Date(conv.updated_at).toLocaleDateString()}</span>
              </div>
            </button>
          ))}
        </div>
      </ScrollArea>
    </div>
  );
}
