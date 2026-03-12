"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Bot } from "lucide-react";

interface AIAnalysisProps {
  content: string;
}

export function AIAnalysis({ content }: AIAnalysisProps) {
  console.log(
    `%c[AIAnalysis] 渲染 — content ${content ? `有内容 (${content.length}字)` : "为空"}`,
    content ? "color: #27AE60" : "color: #E67E22; font-weight: bold"
  );
  if (content && content.length < 100) {
    console.warn("[AIAnalysis] content 过短，可能是错误信息:", content);
  }

  return (
    <Card className="h-full border-berkshire-blue/20 dark:border-berkshire-gold/20 shadow-md">
      <CardHeader className="bg-berkshire-blue/5 dark:bg-berkshire-gold/5 pb-3">
        <CardTitle className="font-serif flex items-center gap-2 text-berkshire-blue dark:text-berkshire-gold">
          <Bot className="h-6 w-6" />
          巴菲特 & 芒格视角
        </CardTitle>
      </CardHeader>
      <CardContent className="pt-6">
        <div className="prose prose-sm dark:prose-invert max-w-none prose-headings:font-serif prose-p:leading-relaxed">
          {content ? (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {content}
            </ReactMarkdown>
          ) : (
            <p className="text-muted-foreground italic">
              AI 分析正在生成中，或者暂时不可用。请稍后刷新查看，或参考上方的量化评分。
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
