# Phase 12: 投资理论学习中心前端

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现设计文档中的投资理论学习中心前端，包括主题浏览、全文搜索、语录库、案例学习、时间线视图和思维模型图谱。

**预估时间:** 1.5天

**依赖:** Phase 10（知识库 API）, Phase 11（前端布局）

---

## 交付物

- [x] 左侧导航目录树组件完成
- [x] 主题详情内容展示组件完成
- [x] 全文搜索功能完成
- [x] 语录展示组件（特殊样式）完成
- [x] 案例学习组件完成
- [x] 时间线视图组件完成
- [x] 思维模型图谱可视化完成
- [x] 页面底部 AI 问答入口完成

---

## Task 1: API 客户端

**Files:**
- Modify: `frontend/src/lib/api.ts`

**Step 1: 添加知识库 API 方法**

```typescript
// 在 api.ts 中添加
export const knowledgeAPI = {
  getTopics: () => fetchAPI<TopicTreeResponse>("/api/knowledge/topics"),
  getTopicDetail: (id: string) =>
    fetchAPI<TopicDetailResponse>(`/api/knowledge/topics/${id}`),
  search: (query: string) =>
    fetchAPI<SearchResponse>(`/api/knowledge/search?q=${encodeURIComponent(query)}`),
  getQuotes: (topic?: string) =>
    fetchAPI<QuoteListResponse>(
      `/api/knowledge/quotes${topic ? `?topic=${topic}` : ""}`
    ),
  getCases: () => fetchAPI<CaseListResponse>("/api/knowledge/cases"),
  getCaseDetail: (id: string) =>
    fetchAPI<CaseDetailResponse>(`/api/knowledge/cases/${id}`),
  getTimeline: () => fetchAPI<TimelineResponse>("/api/knowledge/timeline"),
  getMentalModels: () =>
    fetchAPI<MentalModelListResponse>("/api/knowledge/mental-models"),
  getMentalModelDetail: (id: string) =>
    fetchAPI<MentalModelDetailResponse>(`/api/knowledge/mental-models/${id}`),
};
```

---

## Task 2: 左侧导航目录树

**Files:**
- Create: `frontend/src/components/learn/topic-tree.tsx`

**Step 1: 实现可折叠的树形导航**

```tsx
// frontend/src/components/learn/topic-tree.tsx
"use client";

import { useState } from "react";
import { ChevronRight, ChevronDown, FileText } from "lucide-react";
import { cn } from "@/lib/utils";
import { ScrollArea } from "@/components/ui/scroll-area";

interface TreeNode {
  id: string;
  label: string;
  children?: TreeNode[];
  entry_id?: string;
}

interface TopicTreeProps {
  nodes: TreeNode[];
  selectedId?: string;
  onSelect: (id: string) => void;
}

export function TopicTree({ nodes, selectedId, onSelect }: TopicTreeProps) {
  return (
    <ScrollArea className="h-full">
      <div className="p-4 space-y-1">
        {nodes.map((node) => (
          <TreeItem
            key={node.id}
            node={node}
            selectedId={selectedId}
            onSelect={onSelect}
            depth={0}
          />
        ))}
      </div>
    </ScrollArea>
  );
}

function TreeItem({
  node,
  selectedId,
  onSelect,
  depth,
}: {
  node: TreeNode;
  selectedId?: string;
  onSelect: (id: string) => void;
  depth: number;
}) {
  const [expanded, setExpanded] = useState(depth < 1);
  const hasChildren = node.children && node.children.length > 0;
  const isLeaf = node.entry_id != null;
  const isActive = node.entry_id === selectedId;

  return (
    <div>
      <button
        className={cn(
          "w-full flex items-center gap-2 px-2 py-1.5 rounded text-sm transition-colors",
          isActive
            ? "bg-berkshire-blue/10 text-berkshire-blue dark:text-berkshire-gold font-medium"
            : "text-muted-foreground hover:bg-accent",
        )}
        style={{ paddingLeft: `${depth * 16 + 8}px` }}
        onClick={() => {
          if (isLeaf && node.entry_id) {
            onSelect(node.entry_id);
          } else if (hasChildren) {
            setExpanded(!expanded);
          }
        }}
      >
        {hasChildren && !isLeaf && (
          expanded ? <ChevronDown className="h-3 w-3" /> : <ChevronRight className="h-3 w-3" />
        )}
        {isLeaf && <FileText className="h-3 w-3" />}
        <span className="truncate">{node.label}</span>
      </button>
      {expanded && hasChildren && (
        <div>
          {node.children!.map((child) => (
            <TreeItem
              key={child.id}
              node={child}
              selectedId={selectedId}
              onSelect={onSelect}
              depth={depth + 1}
            />
          ))}
        </div>
      )}
    </div>
  );
}
```

---

## Task 3: 主题内容展示

**Files:**
- Create: `frontend/src/components/learn/topic-content.tsx`
- Create: `frontend/src/components/learn/quote-block.tsx`

**Step 1: 创建语录展示组件**

```tsx
// frontend/src/components/learn/quote-block.tsx
interface QuoteBlockProps {
  text: string;
  textCn?: string;
  author: string;
  source: string;
  year?: number;
}

export function QuoteBlock({ text, textCn, author, source, year }: QuoteBlockProps) {
  return (
    <blockquote className="my-6 border-l-4 border-berkshire-gold bg-berkshire-gold/5 rounded-r-lg p-4">
      <p className="text-base italic font-serif leading-relaxed">
        &ldquo;{textCn || text}&rdquo;
      </p>
      {textCn && text && (
        <p className="text-sm text-muted-foreground mt-2 italic">{text}</p>
      )}
      <footer className="mt-3 text-sm text-muted-foreground">
        — {author === "buffett" ? "沃伦·巴菲特" : "查理·芒格"}
        {source && `, ${source}`}
        {year && ` (${year})`}
      </footer>
    </blockquote>
  );
}
```

**Step 2: 创建主题内容展示组件**

内容区域用 Markdown 渲染器展示知识库文档内容，带有关联主题推荐和相关语录。

安装 markdown 渲染依赖：
```bash
npm install react-markdown remark-gfm
```

---

## Task 4: 全文搜索

**Files:**
- Create: `frontend/src/components/shared/search-bar.tsx`

带有防抖的搜索输入框，调用 `/api/knowledge/search` 接口，展示搜索结果列表。

---

## Task 5: 案例学习组件

**Files:**
- Create: `frontend/src/components/learn/case-study.tsx`

展示投资案例的结构化内容（背景、买入逻辑、持有过程、结果、启示），使用 Card 和 Tabs 组件。

---

## Task 6: 时间线视图

**Files:**
- Create: `frontend/src/components/learn/timeline-view.tsx`

纵向时间线展示致股东信，每个年份显示关键主题和核心语录。

---

## Task 7: 思维模型图谱

**Files:**
- Create: `frontend/src/components/learn/mental-model-graph.tsx`

使用 Recharts 的 RadarChart 或自定义布局展示芒格思维模型体系，按学科分组。

---

## Task 8: 学习中心页面组装

**Files:**
- Modify: `frontend/src/app/learn/page.tsx`
- Create: `frontend/src/app/learn/[topicId]/page.tsx`

**Step 1: 组装学习中心主页面**

左侧目录树 + 右侧内容区布局（参照设计文档页面布局图）。底部嵌入 AI 问答入口组件。

---

## Task 9: 提交

```bash
git add .
git commit -m "feat: phase 12 - learning center frontend with topic tree, search, quotes, timeline, mental models"
```

---

## Review 检查清单

- [ ] 左侧导航目录树可折叠展开
- [ ] 主题内容正确渲染 Markdown
- [ ] 语录使用设计文档定义的特殊样式
- [ ] 全文搜索有防抖和加载状态
- [ ] 时间线视图按年份降序排列
- [ ] 思维模型按学科分组展示
- [ ] 关联主题可点击跳转
- [ ] AI 问答入口链接到 `/chat`
- [ ] 页面加载时有骨架屏
