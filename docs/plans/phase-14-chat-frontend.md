# Phase 14: 投资建议对话前端

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现设计文档中的投资建议对话界面，包括消息流式展示、人格切换、快捷话题、对话历史管理。

**预估时间:** 1天

**依赖:** Phase 11（前端布局）, Phase 13（对话后端）

---

## 交付物

- [x] ChatWindow 组件完成（流式消息展示）
- [x] MessageBubble 组件完成（区分用户/AI，引用链接）
- [x] PersonaSelector 组件完成（巴菲特/芒格切换）
- [x] QuickTopics 组件完成（快捷话题）
- [x] 对话历史侧栏完成
- [x] SSE 流式接收客户端完成

---

## Task 1: SSE 客户端工具

**Files:**
- Create: `frontend/src/lib/sse-client.ts`

**Step 1: 实现 SSE 流式接收**

```typescript
// frontend/src/lib/sse-client.ts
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
}
```

---

## Task 2: 消息气泡组件

**Files:**
- Create: `frontend/src/components/chat/message-bubble.tsx`

**Step 1: 实现消息气泡**

```tsx
// frontend/src/components/chat/message-bubble.tsx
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
```

---

## Task 3: 人格选择器

**Files:**
- Create: `frontend/src/components/chat/persona-selector.tsx`

```tsx
// frontend/src/components/chat/persona-selector.tsx
"use client";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

interface PersonaSelectorProps {
  value: "buffett" | "munger";
  onChange: (persona: "buffett" | "munger") => void;
}

const personas = [
  {
    id: "buffett" as const,
    label: "巴菲特模式",
    description: "友善、幽默、善用比喻",
    initials: "WB",
  },
  {
    id: "munger" as const,
    label: "芒格模式",
    description: "直率、犀利、多学科思维",
    initials: "CM",
  },
];

export function PersonaSelector({ value, onChange }: PersonaSelectorProps) {
  return (
    <div className="flex gap-2">
      {personas.map((p) => (
        <Button
          key={p.id}
          variant={value === p.id ? "default" : "outline"}
          size="sm"
          className={cn(
            value === p.id && "bg-berkshire-blue hover:bg-berkshire-blue/90"
          )}
          onClick={() => onChange(p.id)}
        >
          <span className="font-bold mr-1">{p.initials}</span>
          {p.label}
        </Button>
      ))}
    </div>
  );
}
```

---

## Task 4: 快捷话题

**Files:**
- Create: `frontend/src/components/chat/quick-topics.tsx`

```tsx
// frontend/src/components/chat/quick-topics.tsx
"use client";

import { Badge } from "@/components/ui/badge";

const QUICK_TOPICS = [
  "我该如何开始投资？",
  "如何评估一家公司？",
  "什么是护城河？",
  "当前市场环境分析",
  "帮我检查投资组合",
  "解释安全边际",
];

interface QuickTopicsProps {
  onSelect: (topic: string) => void;
}

export function QuickTopics({ onSelect }: QuickTopicsProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {QUICK_TOPICS.map((topic) => (
        <Badge
          key={topic}
          variant="outline"
          className="cursor-pointer hover:bg-accent px-3 py-1.5 text-sm"
          onClick={() => onSelect(topic)}
        >
          {topic}
        </Badge>
      ))}
    </div>
  );
}
```

---

## Task 5: ChatWindow 主组件

**Files:**
- Create: `frontend/src/components/chat/chat-window.tsx`

组装 PersonaSelector + 消息列表（MessageBubble）+ 输入框 + QuickTopics。

状态管理：
- `messages` — 消息列表
- `persona` — 当前人格
- `conversationId` — 当前对话 ID
- `isLoading` — 加载/流式状态
- `streamingContent` — 流式接收的内容

---

## Task 6: 对话页面组装

**Files:**
- Modify: `frontend/src/app/chat/page.tsx`

左侧对话历史列表 + 右侧 ChatWindow。

---

## Task 7: 提交

```bash
git add .
git commit -m "feat: phase 14 - chat frontend with streaming messages, persona selector, quick topics"
```

---

## Review 检查清单

- [ ] SSE 流式接收和展示正常
- [ ] 流式生成时有打字动画光标
- [ ] 巴菲特/芒格模式切换反映在头像和样式上
- [ ] 快捷话题点击后填入输入框并发送
- [ ] AI 回复中的引用原则可点击（Badge 样式）
- [ ] 对话历史列表可切换不同对话
- [ ] 输入框 Enter 发送，Shift+Enter 换行
- [ ] 空消息不可发送
- [ ] 加载时输入框禁用
