import Link from "next/link";
import { Suspense } from "react";
import { knowledgeAPI } from "@/lib/api";
import { TimelineView } from "@/components/learn/timeline-view";
import { MentalModelGraph } from "@/components/learn/mental-model-graph";
import { QuoteBlock } from "@/components/learn/quote-block";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Loader2 } from "lucide-react";

export default async function LearnPage() {
  // Fetch data in parallel
  const [timelineData, mentalModelsData, quotesData, casesData] = await Promise.all([
    knowledgeAPI.getTimeline().catch(() => ({ entries: [] })),
    knowledgeAPI.getMentalModels().catch(() => ({ models: [], total: 0 })),
    knowledgeAPI.getQuotes().catch(() => ({ quotes: [], total: 0 })),
    knowledgeAPI.getCases().catch(() => ({ cases: [], total: 0 })),
  ]);

  // Get a random quote
  const randomQuote = quotesData.quotes.length > 0 
    ? quotesData.quotes[Math.floor(Math.random() * quotesData.quotes.length)]
    : null;

  return (
    <div className="space-y-8 pb-20">
      <div className="space-y-4">
        <h1 className="text-4xl font-bold font-serif text-berkshire-blue dark:text-berkshire-gold">
          投资智慧殿堂
        </h1>
        <p className="text-xl text-muted-foreground max-w-3xl">
          在这里，你可以系统地学习沃伦·巴菲特和查理·芒格的投资哲学、思维模型和经典案例。
        </p>
      </div>

      {randomQuote && (
        <QuoteBlock
          text={randomQuote.text}
          textCn={randomQuote.text_cn}
          author={randomQuote.author}
          source={randomQuote.source}
          year={randomQuote.year}
        />
      )}

      <Tabs defaultValue="timeline" className="w-full">
        <TabsList className="grid w-full grid-cols-3 max-w-md mx-auto mb-8">
          <TabsTrigger value="timeline">历史时间线</TabsTrigger>
          <TabsTrigger value="models">思维模型</TabsTrigger>
          <TabsTrigger value="cases">经典案例</TabsTrigger>
        </TabsList>
        
        <TabsContent value="timeline">
          <Card>
            <CardHeader>
              <CardTitle>伯克希尔·哈撒韦编年史</CardTitle>
              <CardDescription>跟随巴菲特的足迹，回顾每一个关键时刻</CardDescription>
            </CardHeader>
            <CardContent className="h-[600px]">
              <TimelineView entries={timelineData.entries} />
            </CardContent>
          </Card>
        </TabsContent>
        
        <TabsContent value="models">
          <MentalModelGraph models={mentalModelsData.models} />
        </TabsContent>
        
        <TabsContent value="cases">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {casesData.cases.map((caseStudy) => (
              <Link key={caseStudy.id} href={`/learn/cases/${caseStudy.id}`} className="block h-full">
                <Card className="hover:shadow-lg transition-shadow cursor-pointer h-full">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <CardTitle className="text-xl">{caseStudy.company}</CardTitle>
                      <span className={`px-2 py-1 rounded text-xs font-bold ${
                        caseStudy.outcome === 'success' ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-100' :
                        caseStudy.outcome === 'failure' ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-100' :
                        'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-100'
                      }`}>
                        {caseStudy.outcome === 'success' ? '成功' : caseStudy.outcome === 'failure' ? '失败' : '复杂'}
                      </span>
                    </div>
                    <CardDescription>{caseStudy.year}年 • {caseStudy.author === 'buffett' ? '巴菲特' : '芒格'}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <p className="text-muted-foreground line-clamp-3 mb-4">
                      {caseStudy.summary}
                    </p>
                  <div className="flex flex-wrap gap-2">
                    {caseStudy.key_lessons && Array.isArray(caseStudy.key_lessons) && caseStudy.key_lessons.slice(0, 2).map((lesson, i) => (
                      <span key={i} className="text-xs bg-secondary text-secondary-foreground px-2 py-1 rounded-full">
                        {lesson}
                      </span>
                    ))}
                  </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
