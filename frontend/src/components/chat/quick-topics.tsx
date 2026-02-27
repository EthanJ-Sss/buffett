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
