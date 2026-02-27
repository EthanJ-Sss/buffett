"use client";

import { useState } from "react";
import { ChatWindow } from "@/components/chat/chat-window";
import { ChatHistory } from "@/components/chat/chat-history";

export default function ChatPage() {
  const [selectedConversationId, setSelectedConversationId] = useState<string | null>(null);

  const handleSelectConversation = (id: string) => {
    setSelectedConversationId(id);
  };

  const handleNewChat = () => {
    setSelectedConversationId(null);
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] overflow-hidden">
      {/* Sidebar - hidden on mobile by default */}
      <div className="hidden md:block h-full">
        <ChatHistory
          selectedId={selectedConversationId}
          onSelect={handleSelectConversation}
          onNewChat={handleNewChat}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 h-full p-4 md:p-6 bg-muted/5">
        <ChatWindow 
          key={selectedConversationId || "new"} 
          initialConversationId={selectedConversationId}
        />
      </div>
    </div>
  );
}
