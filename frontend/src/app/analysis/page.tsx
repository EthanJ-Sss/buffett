"use client";

import { useState, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Search, Loader2 } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { ScoreCard } from "@/components/analysis/score-card";
import { MoatRadar } from "@/components/analysis/moat-radar";
import { FinancialChart } from "@/components/analysis/financial-chart";
import { ValuationPanel } from "@/components/analysis/valuation-panel";
import { RiskFactors } from "@/components/analysis/risk-factors";
import { AIAnalysis } from "@/components/analysis/ai-analysis";
import { analysisAPI, financialAPI } from "@/lib/api";
import { ChatWindow } from "@/components/chat/chat-window";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

export default function AnalysisPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const initialTicker = searchParams.get("ticker");

  const [ticker, setTicker] = useState(initialTicker || "");
  const [report, setReport] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialTicker) {
      handleAnalyze(initialTicker);
    }
  }, [initialTicker]);

  const handleAnalyze = async (searchTicker: string) => {
    if (!searchTicker.trim()) return;
    
    setIsLoading(true);
    setError(null);
    try {
      // Fetch analysis report
      const reportData = await analysisAPI.analyze(searchTicker);
      setReport(reportData);
      
      // Fetch historical data for chart
      const historyData = await financialAPI.getHistory(searchTicker);
      setHistory(historyData.history);
      
      // Update URL without reloading
      const newUrl = `/analysis?ticker=${encodeURIComponent(searchTicker)}`;
      window.history.pushState({ path: newUrl }, "", newUrl);
    } catch (err) {
      console.error("Analysis failed:", err);
      setError("分析失败，请检查股票代码是否正确或稍后再试。");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    handleAnalyze(ticker);
  };

  return (
    <div className="container mx-auto py-6 px-4 space-y-8 pb-24">
      {/* Search Header */}
      <div className="flex flex-col items-center justify-center space-y-4 pt-4">
        <h1 className="text-3xl font-bold font-serif text-berkshire-blue dark:text-berkshire-gold">
          公司深度分析
        </h1>
        <form onSubmit={handleSearch} className="flex w-full max-w-lg gap-2">
          <Input
            placeholder="输入股票代码 (例如: AAPL, BRK-B, 0700.HK)"
            value={ticker}
            onChange={(e) => setTicker(e.target.value)}
            className="flex-1"
          />
          <Button type="submit" disabled={isLoading}>
            {isLoading ? <Loader2 className="animate-spin" /> : <Search />}
            <span className="ml-2">分析</span>
          </Button>
        </form>
        {error && <p className="text-red-500 text-sm">{error}</p>}
      </div>

      {report ? (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
          {/* Company Header */}
          <div className="flex items-baseline justify-between border-b pb-4">
            <div>
              <h2 className="text-4xl font-bold text-berkshire-blue dark:text-berkshire-gold">
                {report.company_name}
              </h2>
              <p className="text-muted-foreground text-lg">
                {report.ticker} • {report.quote.sector} • {report.quote.price} {report.quote.currency}
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm text-muted-foreground">分析时间</p>
              <p className="font-medium">{new Date(report.created_at).toLocaleDateString()}</p>
            </div>
          </div>

          {/* Top Row: Score & AI Analysis */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-1 space-y-6">
              <ScoreCard
                overallScore={report.scores.overall_score}
                overallLevel={report.scores.overall_level}
                dimensions={report.scores.dimensions}
                companyName={report.company_name}
              />
              <RiskFactors risks={report.risks} />
            </div>
            <div className="lg:col-span-2">
              <AIAnalysis content={report.ai_analysis} />
            </div>
          </div>

          {/* Middle Row: Charts & Valuation */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <MoatRadar
              data={report.scores.dimensions.map((d: any) => ({
                subject: d.label,
                score: d.score,
              }))}
            />
            <div className="lg:col-span-2">
              <FinancialChart
                data={history.map((h: any) => ({
                  date: h.date.substring(0, 4), // Just year for simplicity
                  revenue: h.close * h.volume, // Mock revenue if not available in history
                  // In real app, we'd map actual financial history here
                  // For now, let's use price as a proxy for trend visualization
                  netIncome: h.close, 
                }))}
              />
            </div>
          </div>

          {/* Bottom Row: Valuation */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ValuationPanel
              currentPrice={report.quote.price}
              valuations={report.valuation.valuations}
            />
            {/* Placeholder for Management Quality or other details */}
          </div>
        </div>
      ) : (
        !isLoading && (
          <div className="text-center py-20 text-muted-foreground">
            <p className="text-lg">输入股票代码开始分析</p>
            <p className="text-sm mt-2">支持美股、港股、A股</p>
          </div>
        )
      )}

      {/* Floating Chat Button */}
      <Dialog>
        <DialogTrigger asChild>
          <Button
            className="fixed bottom-6 right-6 rounded-full h-14 w-14 shadow-xl bg-berkshire-blue hover:bg-berkshire-blue/90 text-white"
            size="icon"
          >
            <span className="text-2xl">💬</span>
          </Button>
        </DialogTrigger>
        <DialogContent className="sm:max-w-[500px] h-[600px] flex flex-col p-0">
          <DialogHeader className="px-4 py-2 border-b">
            <DialogTitle>AI 投资顾问</DialogTitle>
          </DialogHeader>
          <div className="flex-1 overflow-hidden">
            <ChatWindow initialConversationId={null} />
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
