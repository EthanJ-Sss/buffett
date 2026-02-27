"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { QuoteBlock } from "./quote-block";
import { TopicDetailResponse } from "@/lib/types";
import { cn } from "@/lib/utils";

interface TopicContentProps {
  data: TopicDetailResponse;
}

export function TopicContent({ data }: TopicContentProps) {
  const { entry, content, related_entries, quotes } = data;

  return (
    <div className="max-w-4xl mx-auto pb-20">
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-4">
          <Badge variant={entry.author === "buffett" ? "default" : "secondary"}>
            {entry.author === "buffett" ? "巴菲特" : entry.author === "munger" ? "芒格" : "巴菲特 & 芒格"}
          </Badge>
          <Badge variant="outline">{entry.type}</Badge>
          <Badge variant="outline" className={cn(
            entry.difficulty === "beginner" ? "text-green-600 border-green-200" :
            entry.difficulty === "intermediate" ? "text-yellow-600 border-yellow-200" :
            "text-red-600 border-red-200"
          )}>
            {entry.difficulty === "beginner" ? "入门" : entry.difficulty === "intermediate" ? "进阶" : "高阶"}
          </Badge>
        </div>
        <h1 className="text-4xl font-bold mb-4 font-serif text-berkshire-blue dark:text-berkshire-gold">
          {entry.title}
        </h1>
        <p className="text-lg text-muted-foreground leading-relaxed">
          {entry.summary}
        </p>
      </div>

      <Separator className="my-8" />

      <div className="prose prose-lg dark:prose-invert max-w-none prose-headings:font-serif prose-headings:text-berkshire-blue dark:prose-headings:text-berkshire-gold prose-a:text-berkshire-blue dark:prose-a:text-berkshire-gold">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {content}
        </ReactMarkdown>
      </div>

      {quotes && quotes.length > 0 && (
        <div className="mt-12">
          <h2 className="text-2xl font-bold mb-6 font-serif">相关语录</h2>
          <div className="space-y-6">
            {quotes.map((quote, index) => (
              <QuoteBlock
                key={index}
                text={quote.text}
                textCn={quote.text_cn}
                author={quote.author}
                source={quote.source}
                year={quote.year}
              />
            ))}
          </div>
        </div>
      )}

      {related_entries && related_entries.length > 0 && (
        <div className="mt-12">
          <h2 className="text-2xl font-bold mb-6 font-serif">关联主题</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {related_entries.map((related) => (
              <Card key={related.id} className="hover:bg-accent transition-colors cursor-pointer">
                <CardHeader>
                  <CardTitle className="text-lg">{related.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground line-clamp-2">
                    {related.summary}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
