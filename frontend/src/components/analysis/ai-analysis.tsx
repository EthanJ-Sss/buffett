"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Bot } from "lucide-react";

interface AIAnalysisProps {
  content: string;
}

export function AIAnalysis({ content }: AIAnalysisProps) {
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
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {content}
          </ReactMarkdown>
        </div>
      </CardContent>
    </Card>
  );
}
