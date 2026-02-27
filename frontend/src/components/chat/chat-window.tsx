"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Loader2, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { MessageBubble } from "./message-bubble";
import { PersonaSelector } from "./persona-selector";
import { QuickTopics } from "./quick-topics";
import { sendChatMessage } from "@/lib/sse-client";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  persona?: "buffett" | "munger";
  references?: Array<{ entry_id: string; title: string; score: number }>;
}

interface ChatWindowProps {
  initialConversationId?: string | null;
}

export function ChatWindow({ initialConversationId }: ChatWindowProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [persona, setPersona] = useState<"buffett" | "munger">("buffett");
  const [conversationId, setConversationId] = useState<string | null>(initialConversationId || null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (initialConversationId) {
      setConversationId(initialConversationId);
      const fetchConversation = async () => {
        try {
          const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
          const res = await fetch(`${API_BASE}/api/chat/conversations/${initialConversationId}`);
          if (res.ok) {
            const data = await res.json();
            setMessages(data.messages);
            setPersona(data.persona);
          }
        } catch (error) {
          console.error("Failed to fetch conversation:", error);
        }
      };
      fetchConversation();
    } else {
      setConversationId(null);
      setMessages([]);
    }
  }, [initialConversationId]);

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const handleSend = async (text: string = input) => {
    if (!text.trim() || isLoading) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      role: "user",
      content: text,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setIsLoading(true);

    // Placeholder for assistant message
    const assistantMsgId = (Date.now() + 1).toString();
    setMessages((prev) => [
      ...prev,
      {
        id: assistantMsgId,
        role: "assistant",
        content: "",
        persona,
        references: [],
      },
    ]);

    await sendChatMessage(text, persona, conversationId, {
      onChunk: (chunk) => {
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMsgId
              ? { ...msg, content: msg.content + chunk }
              : msg
          )
        );
      },
      onSources: (sources) => {
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMsgId ? { ...msg, references: sources } : msg
          )
        );
      },
      onMetadata: (meta) => {
        if (meta.conversation_id) {
          setConversationId(meta.conversation_id);
        }
      },
      onError: (err) => {
        console.error("Chat error:", err);
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMsgId
              ? { ...msg, content: msg.content + "\n\n*[发生错误: " + err + "]*" }
              : msg
          )
        );
        setIsLoading(false);
      },
      onDone: () => {
        setIsLoading(false);
        // Focus input after response
        setTimeout(() => inputRef.current?.focus(), 100);
      },
    });
  };

  const handleClear = () => {
    setMessages([]);
    setConversationId(null);
  };

  return (
    <div className="flex flex-col h-full bg-background rounded-lg border shadow-sm overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b bg-muted/30">
        <PersonaSelector value={persona} onChange={setPersona} />
        <Button
          variant="ghost"
          size="icon"
          onClick={handleClear}
          title="清空对话"
          className="text-muted-foreground hover:text-destructive"
        >
          <Trash2 className="h-4 w-4" />
        </Button>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-hidden relative">
        <ScrollArea className="h-full px-4 py-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-[400px] text-center space-y-8 opacity-80">
              <div className="space-y-2">
                <h2 className="text-2xl font-serif font-bold text-berkshire-blue dark:text-berkshire-gold">
                  向 {persona === "buffett" ? "巴菲特" : "芒格"} 提问
                </h2>
                <p className="text-muted-foreground">
                  基于伯克希尔·哈撒韦 50 年智慧的 AI 投资顾问
                </p>
              </div>
              <QuickTopics onSelect={(topic) => handleSend(topic)} />
            </div>
          ) : (
            <div className="space-y-6 pb-4">
              {messages.map((msg) => (
                <MessageBubble
                  key={msg.id}
                  role={msg.role}
                  content={msg.content}
                  persona={msg.persona}
                  references={msg.references}
                  isStreaming={isLoading && msg.role === "assistant" && msg.id === messages[messages.length - 1].id}
                />
              ))}
              <div ref={bottomRef} />
            </div>
          )}
        </ScrollArea>
      </div>
      
      {/* Input Area */}
      <div className="p-4 border-t bg-background">
        <div className="flex gap-2 max-w-4xl mx-auto">
          <Input
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder={
              isLoading
                ? "正在思考..."
                : `问问${persona === "buffett" ? "巴菲特" : "芒格"}关于投资的想法...`
            }
            disabled={isLoading}
            className="flex-1"
          />
          <Button onClick={() => handleSend()} disabled={isLoading || !input.trim()}>
            {isLoading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
            <span className="sr-only">发送</span>
          </Button>
        </div>
        <p className="text-xs text-center text-muted-foreground mt-2">
          AI 回答仅供参考，不构成投资建议。
        </p>
      </div>
    </div>
  );
}
