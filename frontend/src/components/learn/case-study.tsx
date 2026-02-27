"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { CaseDetailResponse } from "@/lib/types";
import { cn } from "@/lib/utils";

interface CaseStudyProps {
  data: CaseDetailResponse;
}

export function CaseStudy({ data }: CaseStudyProps) {
  const { case: caseData, content } = data;

  return (
    <div className="max-w-4xl mx-auto pb-20">
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-4">
          <Badge variant={caseData.author === "buffett" ? "default" : "secondary"}>
            {caseData.author === "buffett" ? "巴菲特" : "芒格"}
          </Badge>
          <Badge variant="outline">{caseData.year}</Badge>
          <Badge variant="outline" className={cn(
            caseData.outcome === "success" ? "text-green-600 border-green-200" :
            caseData.outcome === "failure" ? "text-red-600 border-red-200" :
            "text-yellow-600 border-yellow-200"
          )}>
            {caseData.outcome === "success" ? "成功案例" : caseData.outcome === "failure" ? "失败教训" : "复杂案例"}
          </Badge>
        </div>
        <h1 className="text-4xl font-bold mb-2 font-serif text-berkshire-blue dark:text-berkshire-gold">
          {caseData.company} {caseData.ticker && `(${caseData.ticker})`}
        </h1>
        <p className="text-lg text-muted-foreground leading-relaxed">
          {caseData.summary}
        </p>
      </div>

      <Tabs defaultValue="analysis" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="analysis">深度分析</TabsTrigger>
          <TabsTrigger value="lessons">关键启示</TabsTrigger>
        </TabsList>
        <TabsContent value="analysis" className="mt-6">
          <Card>
            <CardContent className="pt-6">
              <div className="prose prose-lg dark:prose-invert max-w-none prose-headings:font-serif prose-headings:text-berkshire-blue dark:prose-headings:text-berkshire-gold">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {content}
                </ReactMarkdown>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="lessons" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>从 {caseData.company} 案例中学到的</CardTitle>
              <CardDescription>巴菲特与芒格的投资智慧结晶</CardDescription>
            </CardHeader>
            <CardContent>
              <ul className="space-y-4">
                {caseData.key_lessons.map((lesson, index) => (
                  <li key={index} className="flex items-start gap-3 p-4 rounded-lg bg-accent/50">
                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-berkshire-blue text-xs font-bold text-white dark:bg-berkshire-gold dark:text-black">
                      {index + 1}
                    </span>
                    <p className="text-base leading-relaxed">{lesson}</p>
                  </li>
                ))}
              </ul>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
