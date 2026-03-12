"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Search, Loader2, Upload, Copy, ChevronDown, ChevronUp, FileDown } from "lucide-react";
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
import { PDFReport } from "@/components/analysis/pdf-report";
import { exportReportPDF, generatePDFFilename } from "@/lib/pdf-export";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

const LLM_PROMPT_TEMPLATE = `请帮我查找以下公司的真实财务数据，并严格按照下方 JSON 格式返回。所有数值使用原始数字（不要缩写），百分比用数字表示（如 25.3 代表 25.3%），增长率用小数表示（如 0.08 代表 8%）。

公司名称: {{COMPANY_NAME}}

请返回如下格式的 JSON（只返回 JSON，不要其他文字）:

\`\`\`json
{
  "company_name": "公司全名",
  "ticker": "股票代码",
  "price": 当前股价,
  "market_cap": 总市值,
  "currency": "USD",
  "sector": "行业大类",
  "industry": "细分行业",
  "pe_ratio": 市盈率TTM,
  "pb_ratio": 市净率,
  "forward_pe": 前瞻市盈率,
  "dividend_yield": 股息率(小数如0.005),
  "shares_outstanding": 流通股数,
  "roe": ROE百分比,
  "roa": ROA百分比,
  "net_margin": 净利润率百分比,
  "gross_margin": 毛利率百分比,
  "debt_to_equity": 负债权益比,
  "current_ratio": 流动比率,
  "free_cash_flow": 自由现金流,
  "revenue_growth": 收入增长率(小数),
  "earnings_growth": 盈利增长率(小数),
  "net_income": 净利润,
  "depreciation": 折旧摊销,
  "capex": 资本支出(正数),
  "working_capital_change": 营运资金变动,
  "historical_metrics": [
    {
      "year": "年份",
      "revenue": 营业收入,
      "netIncome": 净利润,
      "roe": ROE百分比,
      "debtToEquity": 负债权益比,
      "grossMargin": 毛利率百分比,
      "netMargin": 净利润率百分比,
      "freeCashFlow": 自由现金流
    }
  ]
}
\`\`\`

注意：
1. historical_metrics 请提供最近 4-5 年的数据，按年份从早到晚排列
2. 所有金额单位为该币种的基本单位（如美元、港元、人民币）
3. 如果某个字段确实无法获取，填 null
4. 请确保数据的准确性，优先使用最新年报/季报数据`;


export default function AnalysisPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const initialTicker = searchParams.get("ticker");

  const [ticker, setTicker] = useState(initialTicker || "");
  const [report, setReport] = useState<any>(null);
  const [financialData, setFinancialData] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [logs, setLogs] = useState<string[]>([]);
  const analyzingRef = useRef(false);

  const [showUpload, setShowUpload] = useState(false);
  const [uploadJson, setUploadJson] = useState("");
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [uploadedData, setUploadedData] = useState<any>(null);
  const [promptCopied, setPromptCopied] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const pdfRef = useRef<HTMLDivElement>(null);

  const handleExportPDF = useCallback(async () => {
    if (!report || !pdfRef.current || isExporting) return;
    setIsExporting(true);
    try {
      const filename = generatePDFFilename(report.ticker, report.company_name);
      await exportReportPDF(pdfRef.current, {
        filename,
        onProgress: (stage) => addLog(`[PDF] ${stage}`),
      });
      addLog("[PDF] 导出完成");
    } catch (err: any) {
      console.error("PDF export failed:", err);
      addLog(`[PDF] 导出失败: ${err.message || err}`);
    } finally {
      setIsExporting(false);
    }
  }, [report, isExporting]);

  useEffect(() => {
    if (initialTicker) {
      handleAnalyze(initialTicker);
    }
  }, [initialTicker]);

  const addLog = (message: string) => {
    setLogs(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  };

  const handleParseUpload = (json: string) => {
    setUploadError(null);
    if (!json.trim()) {
      setUploadedData(null);
      return;
    }
    try {
      let cleaned = json.trim();
      if (cleaned.startsWith("```")) {
        cleaned = cleaned.replace(/^```(?:json)?\s*\n?/, "").replace(/\n?```\s*$/, "");
      }
      const data = JSON.parse(cleaned);
      if (!data.company_name || !data.ticker || !data.price) {
        setUploadError("JSON 缺少必填字段: company_name, ticker, price");
        return;
      }
      setUploadedData(data);
      setTicker(data.ticker);
      setUploadError(null);
    } catch (e: any) {
      setUploadError(`JSON 解析失败: ${e.message}`);
      setUploadedData(null);
    }
  };

  const handleCopyPrompt = () => {
    const prompt = LLM_PROMPT_TEMPLATE.replace("{{COMPANY_NAME}}", ticker || "Apple Inc. (AAPL)");
    navigator.clipboard.writeText(prompt);
    setPromptCopied(true);
    setTimeout(() => setPromptCopied(false), 2000);
  };

  const handleAnalyze = async (searchTicker: string) => {
    if (!searchTicker.trim()) return;
    if (analyzingRef.current) {
      console.warn("[Analysis] 已有分析任务在运行中，跳过重复调用");
      return;
    }
    analyzingRef.current = true;

    setIsLoading(true);
    setError(null);
    setLogs([]);
    setReport(null);
    setFinancialData([]);

    const totalT0 = performance.now();
    console.group(`%c[Analysis] 开始深度分析: ${searchTicker}`, "color: #8E44AD; font-weight: bold; font-size: 14px");
    console.time("[Analysis] 总耗时");

    try {
      const useUpload = !!uploadedData;
      addLog(useUpload
        ? `🚀 使用自定义数据分析 ${searchTicker}...`
        : `🚀 开始分析 ${searchTicker}...`
      );

      // ── Step 1: 分析报告 ──
      addLog(useUpload ? `📊 步骤 1/3: 使用上传数据分析...` : `📊 步骤 1/3: 获取分析报告...`);
      console.group("%c[Step 1/3] POST /api/analysis/analyze", "color: #2980B9; font-weight: bold");
      console.time("[Step 1] 分析报告耗时");
      const reportData = await analysisAPI.analyze(searchTicker, undefined, useUpload ? uploadedData : undefined);
      console.timeEnd("[Step 1] 分析报告耗时");

      console.log("%c报告概览:", "font-weight: bold");
      console.log("  公司:", reportData.company_name, `(${reportData.ticker})`);
      console.log("  股价:", reportData.quote?.price, reportData.quote?.currency);
      console.log("  市值:", reportData.quote?.market_cap);
      console.log("  行业:", reportData.quote?.sector, "/", reportData.quote?.industry);
      console.log("  is_mock:", reportData.data_is_mock);
      console.log("  shares_outstanding:", reportData.quote?.shares_outstanding);

      console.log("%c评分:", "font-weight: bold");
      console.log("  综合:", reportData.scores?.overall_score?.toFixed(1), "/100", `(${reportData.scores?.overall_level})`);
      (reportData.scores?.dimensions || []).forEach((d: any) => {
        console.log(`  ${d.label}: ${d.score?.toFixed(1)}/100 (权重${d.weight}) [${d.level}]`);
        (d.criteria || []).forEach((c: any) => {
          console.log(`    └ ${c.label}: ${c.score?.toFixed(1)} — ${c.explanation}`);
        });
      });

      console.log("%c估值:", "font-weight: bold");
      console.log("  当前股价:", reportData.valuation?.current_price);
      console.log("  平均内在价值:", reportData.valuation?.average_intrinsic_value);
      console.log("  平均安全边际:", reportData.valuation?.average_margin_of_safety, "%");
      console.log("  综合判断:", reportData.valuation?.overall_verdict);
      (reportData.valuation?.valuations || []).forEach((v: any) => {
        console.log(`  [${v.method}] ${v.label}: 内在价值=${v.intrinsic_value_per_share}, 安全边际=${v.margin_of_safety}%, 判断=${v.verdict}`);
        if (v.details) console.log("    details:", v.details);
      });

      console.log("%c风险:", "font-weight: bold");
      (reportData.risks || []).forEach((r: any) => {
        const icon = r.triggered ? "🔴" : "🟢";
        console.log(`  ${icon} [${r.severity}] ${r.label}: ${r.description}`);
      });

      console.log("%cAI 分析:", "font-weight: bold");
      console.log("  状态:", reportData.ai_analysis_status);
      console.log("  内容长度:", reportData.ai_analysis?.length || 0, "字符");
      if (reportData.ai_analysis) {
        console.log("  前200字:", reportData.ai_analysis.substring(0, 200) + "...");
      }

      console.groupEnd(); // Step 1

      addLog(`✓ 分析报告获取成功`);
      addLog(`  - 公司: ${reportData.company_name}`);
      addLog(`  - 综合评分: ${reportData.scores.overall_score.toFixed(0)}/100`);
      addLog(`  - AI分析: ${reportData.ai_analysis_status === "success" ? "✓ 成功" : reportData.ai_analysis_status === "failed" ? "✗ 失败" : "⚠ 内容为空"} (${reportData.ai_analysis?.length || 0}字)`);
      addLog(`  - 估值方法: ${(reportData.valuation?.valuations || []).map((v: any) => v.label).join(", ")}`);
      if (reportData.data_is_mock) {
        addLog(`⚠️ 注意: 当前使用模拟数据，真实数据获取失败`);
      }
      setReport(reportData);

      // ── Step 2: 历史财务数据 ──
      console.group("%c[Step 2/3] 历史财务数据", "color: #2980B9; font-weight: bold");
      console.time("[Step 2] 历史财务耗时");

      let rawData: any[] = [];
      if (useUpload && uploadedData.historical_metrics?.length > 0) {
        addLog(`📈 步骤 2/3: 使用上传的历史财务数据...`);
        rawData = uploadedData.historical_metrics;
        console.log("使用上传数据:", rawData.length, "年");
      } else {
        addLog(`📈 步骤 2/3: 获取历史财务数据...`);
        try {
          const metricsData = await financialAPI.getHistoricalMetrics(searchTicker);
          rawData = metricsData.data || [];
        } catch (histErr: any) {
          console.error("历史财务数据获取失败:", histErr);
          addLog(`⚠️ 历史财务数据获取失败: ${histErr.message || histErr}`);
        }
      }
      console.timeEnd("[Step 2] 历史财务耗时");

      if (rawData.length > 0) {
        console.log("数据条数:", rawData.length);
        console.table(rawData);

        const chartData = rawData.map((d: any) => ({
          date: d.year,
          revenue: d.revenue,
          netIncome: d.netIncome,
          roe: d.roe,
          netMargin: d.netMargin,
          debtToEquity: d.debtToEquity,
          freeCashFlow: d.freeCashFlow,
        }));

        setFinancialData(chartData);
        addLog(`✓ 历史财务数据加载成功 (${chartData.length} 年)`);
      } else {
        setFinancialData([]);
        addLog(`⚠️ 无历史财务数据`);
      }
      console.groupEnd(); // Step 2

      // ── Step 3: 渲染 ──
      const totalElapsed = ((performance.now() - totalT0) / 1000).toFixed(1);
      addLog(`✓ 步骤 3/3: 渲染完成`);
      addLog(`🎉 分析完成！总耗时 ${totalElapsed}s`);

      const newUrl = `/analysis?ticker=${encodeURIComponent(searchTicker)}`;
      window.history.pushState({ path: newUrl }, "", newUrl);
    } catch (err: any) {
      const totalElapsed = ((performance.now() - totalT0) / 1000).toFixed(1);
      console.error(`%c[Analysis] 分析失败 (${totalElapsed}s):`, "color: #E74C3C; font-weight: bold", err);
      addLog(`❌ 分析失败 (${totalElapsed}s): ${err.message || err}`);
      setError("分析失败，请检查股票代码是否正确或稍后再试。");
    } finally {
      console.timeEnd("[Analysis] 总耗时");
      console.groupEnd(); // Analysis
      setIsLoading(false);
      analyzingRef.current = false;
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

        {/* Upload Toggle */}
        <button
          type="button"
          onClick={() => setShowUpload(!showUpload)}
          className="flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          <Upload className="h-4 w-4" />
          自定义数据分析
          {showUpload ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
        </button>
      </div>

      {/* Upload Panel */}
      {showUpload && (
        <div className="max-w-4xl mx-auto space-y-4">
          <div className="bg-card border rounded-lg p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-lg">自定义数据分析</h3>
              {uploadedData && (
                <span className="text-xs bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300 px-2 py-1 rounded-full">
                  已加载: {uploadedData.company_name} ({uploadedData.ticker})
                </span>
              )}
            </div>

            <p className="text-sm text-muted-foreground">
              将以下 Prompt 复制到任意 LLM（ChatGPT / Claude / Gemini 等），输入公司名获取数据，然后把返回的 JSON 粘贴到下方。
            </p>

            {/* LLM Prompt 模板 */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium">第 1 步：复制 Prompt 到其他 LLM</label>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleCopyPrompt}
                  className="h-7 text-xs"
                >
                  <Copy className="h-3 w-3 mr-1" />
                  {promptCopied ? "已复制!" : "复制 Prompt"}
                </Button>
              </div>
              <pre className="bg-slate-100 dark:bg-slate-800 border rounded-md p-3 text-xs font-mono whitespace-pre-wrap max-h-[200px] overflow-y-auto select-all">
                {LLM_PROMPT_TEMPLATE.replace("{{COMPANY_NAME}}", ticker || "Apple Inc. (AAPL)")}
              </pre>
            </div>

            {/* JSON 粘贴区 */}
            <div className="space-y-2">
              <label className="text-sm font-medium">第 2 步：粘贴 LLM 返回的 JSON</label>
              <textarea
                className="w-full h-[200px] bg-slate-50 dark:bg-slate-900 border rounded-md p-3 text-xs font-mono resize-y focus:outline-none focus:ring-2 focus:ring-ring"
                placeholder='将 LLM 返回的 JSON 粘贴到这里...&#10;&#10;支持直接粘贴带 ```json 代码块的内容，会自动去除标记。'
                value={uploadJson}
                onChange={(e) => {
                  setUploadJson(e.target.value);
                  handleParseUpload(e.target.value);
                }}
              />
              {uploadError && (
                <p className="text-red-500 text-xs">{uploadError}</p>
              )}
              {uploadedData && !uploadError && (
                <div className="text-xs text-green-600 dark:text-green-400 space-y-1">
                  <p>JSON 解析成功，识别到以下数据:</p>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-x-4 gap-y-1 bg-green-50 dark:bg-green-900/20 rounded p-2">
                    <span>股价: {uploadedData.price} {uploadedData.currency}</span>
                    <span>市值: {(uploadedData.market_cap / 1e9).toFixed(0)}B</span>
                    <span>PE: {uploadedData.pe_ratio ?? "N/A"}</span>
                    <span>ROE: {uploadedData.roe ?? "N/A"}%</span>
                    <span>净利率: {uploadedData.net_margin ?? "N/A"}%</span>
                    <span>FCF: {uploadedData.free_cash_flow ? (uploadedData.free_cash_flow / 1e9).toFixed(1) + "B" : "N/A"}</span>
                    <span>增长: {uploadedData.revenue_growth != null ? (uploadedData.revenue_growth * 100).toFixed(1) + "%" : "N/A"}</span>
                    <span>历史: {uploadedData.historical_metrics?.length || 0} 年</span>
                  </div>
                </div>
              )}
            </div>

            <div className="flex gap-2">
              <Button
                onClick={() => handleAnalyze(uploadedData?.ticker || ticker)}
                disabled={isLoading || !uploadedData}
                className="flex-1"
              >
                {isLoading ? <Loader2 className="animate-spin mr-2 h-4 w-4" /> : <Upload className="mr-2 h-4 w-4" />}
                使用自定义数据分析
              </Button>
              {uploadedData && (
                <Button
                  variant="outline"
                  onClick={() => {
                    setUploadJson("");
                    setUploadedData(null);
                    setUploadError(null);
                  }}
                >
                  清除数据
                </Button>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Analysis Logs */}
      {logs.length > 0 && (
        <div className="max-w-4xl mx-auto">
          <div className="bg-slate-900 text-green-400 p-4 rounded-lg font-mono text-sm space-y-1 max-h-[300px] overflow-y-auto">
            {logs.map((log, i) => (
              <div key={i} className="whitespace-pre-wrap">{log}</div>
            ))}
          </div>
        </div>
      )}

      {report ? (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
          {/* Mock Data Warning */}
          {report.data_is_mock && (
            <div className="bg-yellow-50 dark:bg-yellow-900/30 border border-yellow-200 dark:border-yellow-700 rounded-lg p-3 text-yellow-800 dark:text-yellow-200 text-sm">
              ⚠️ 当前使用模拟数据 — 真实财务数据获取失败，以下分析结果仅供参考。
            </div>
          )}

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
            <div className="flex items-center gap-4">
              <Button
                variant="outline"
                size="sm"
                onClick={handleExportPDF}
                disabled={isExporting}
                className="gap-2"
              >
                {isExporting ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <FileDown className="h-4 w-4" />
                )}
                {isExporting ? "生成中..." : "导出 PDF"}
              </Button>
              <div className="text-right">
                <p className="text-sm text-muted-foreground">分析时间</p>
                <p className="font-medium">{new Date(report.created_at).toLocaleDateString()}</p>
              </div>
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
              <FinancialChart data={financialData} />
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

      {/* Hidden PDF Render Container */}
      {report && (
        <div
          style={{
            position: "fixed",
            left: "-9999px",
            top: 0,
            width: 794,
            zIndex: -1,
            pointerEvents: "none",
          }}
        >
          <PDFReport ref={pdfRef} report={report} financialData={financialData} />
        </div>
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
