# Phase 19: 公司分析仪表盘前端

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现设计文档中的公司分析仪表盘前端页面，包括搜索、评分卡、护城河雷达图、财务图表、估值面板、风险清单和 AI 分析展示。

**预估时间:** 1.5天

**依赖:** Phase 11（前端布局）, Phase 18（AI 分析报告 API）

---

## 交付物

- [x] 公司搜索输入组件完成
- [x] ScoreCard（总分+四维评分）组件完成
- [x] MoatRadar（护城河雷达图）组件完成
- [x] FinancialChart（10年财务趋势图）组件完成
- [x] ValuationPanel（内在价值估值区间）组件完成
- [x] RiskFactors（红/黄/绿风险清单）组件完成
- [x] AI 分析文字展示组件完成
- [x] 页面内 AI 深度对话入口完成

---

## Task 1: 分析 API 客户端

**Files:**
- Modify: `frontend/src/lib/api.ts`

**Step 1: 添加分析和财务 API 方法**

```typescript
export const analysisAPI = {
  search: (query: string) =>
    fetchAPI<{ results: any[] }>(`/api/analysis/search?q=${encodeURIComponent(query)}`),
  analyze: (ticker: string, manualData?: Record<string, any>) =>
    fetchAPI<AnalysisReport>("/api/analysis/analyze", {
      method: "POST",
      body: JSON.stringify({ ticker, manual_data: manualData }),
    }),
  getReport: (id: string) =>
    fetchAPI<AnalysisReport>(`/api/analysis/report/${id}`),
  getHistory: () =>
    fetchAPI<{ reports: any[] }>("/api/analysis/history"),
};

export const financialAPI = {
  getQuote: (ticker: string) =>
    fetchAPI<any>(`/api/financial/quote/${ticker}`),
  getHistory: (ticker: string, period?: string) =>
    fetchAPI<any>(`/api/financial/history/${ticker}?period=${period || "10y"}`),
};
```

---

## Task 2: ScoreCard 组件

**Files:**
- Create: `frontend/src/components/analysis/score-card.tsx`

**Step 1: 实现总分和四维评分展示**

```tsx
// frontend/src/components/analysis/score-card.tsx
"use client";

import { cn } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface DimensionScore {
  dimension: string;
  label: string;
  score: number;
  weight: number;
  level: string;
}

interface ScoreCardProps {
  overallScore: number;
  overallLevel: string;
  dimensions: DimensionScore[];
  companyName: string;
}

function scoreColor(score: number): string {
  if (score >= 80) return "text-green-500";
  if (score >= 60) return "text-yellow-500";
  if (score >= 40) return "text-orange-500";
  return "text-red-500";
}

function progressColor(score: number): string {
  if (score >= 80) return "bg-green-500";
  if (score >= 60) return "bg-yellow-500";
  if (score >= 40) return "bg-orange-500";
  return "bg-red-500";
}

export function ScoreCard({ overallScore, overallLevel, dimensions, companyName }: ScoreCardProps) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="font-serif flex items-center justify-between">
          <span>巴菲特-芒格评分</span>
          <span className={cn("text-3xl font-bold", scoreColor(overallScore))}>
            {overallScore.toFixed(0)}/100
          </span>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {dimensions.map((dim) => (
          <div key={dim.dimension} className="space-y-1">
            <div className="flex justify-between text-sm">
              <span>{dim.label}</span>
              <span className={cn("font-medium", scoreColor(dim.score))}>
                {dim.score.toFixed(0)}/100
              </span>
            </div>
            <div className="h-2 bg-muted rounded-full overflow-hidden">
              <div
                className={cn("h-full rounded-full transition-all", progressColor(dim.score))}
                style={{ width: `${dim.score}%` }}
              />
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
```

---

## Task 3: MoatRadar 护城河雷达图

**Files:**
- Create: `frontend/src/components/analysis/moat-radar.tsx`

**Step 1: 使用 Recharts RadarChart 展示护城河各维度**

```tsx
// frontend/src/components/analysis/moat-radar.tsx
"use client";

import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  ResponsiveContainer,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface MoatRadarProps {
  data: Array<{ subject: string; score: number }>;
}

export function MoatRadar({ data }: MoatRadarProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-serif">护城河分析</CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
            <PolarRadiusAxis angle={30} domain={[0, 100]} />
            <Radar
              name="评分"
              dataKey="score"
              stroke="#1a365d"
              fill="#1a365d"
              fillOpacity={0.3}
            />
          </RadarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
```

---

## Task 4: FinancialChart 财务趋势图

**Files:**
- Create: `frontend/src/components/analysis/financial-chart.tsx`

使用 Recharts LineChart 展示 10 年关键财务指标趋势（收入、净利润、ROE、负债率）。

---

## Task 5: ValuationPanel 估值面板

**Files:**
- Create: `frontend/src/components/analysis/valuation-panel.tsx`

展示多种估值方法的结果对比：
- DCF 内在价值
- 股东盈余法内在价值
- PE 相对估值
- 安全边际百分比
- 综合判断（低估/合理/高估）

使用 BarChart 展示不同方法的估值区间 vs 当前价格。

---

## Task 6: RiskFactors 风险清单

**Files:**
- Create: `frontend/src/components/analysis/risk-factors.tsx`

**Step 1: 实现风险因素列表**

```tsx
// frontend/src/components/analysis/risk-factors.tsx
"use client";

import { AlertTriangle, AlertCircle, CheckCircle, XCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface RiskFactor {
  id: string;
  label: string;
  severity: "critical" | "high" | "medium" | "low";
  description: string;
  triggered: boolean;
}

interface RiskFactorsProps {
  risks: RiskFactor[];
}

const severityConfig = {
  critical: { icon: XCircle, color: "text-red-600", bg: "bg-red-50" },
  high: { icon: AlertTriangle, color: "text-red-500", bg: "bg-red-50" },
  medium: { icon: AlertCircle, color: "text-yellow-500", bg: "bg-yellow-50" },
  low: { icon: CheckCircle, color: "text-green-500", bg: "bg-green-50" },
};

export function RiskFactors({ risks }: RiskFactorsProps) {
  const triggered = risks.filter((r) => r.triggered);
  const clear = risks.filter((r) => !r.triggered);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-serif">风险因素</CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        {triggered.map((risk) => {
          const config = severityConfig[risk.severity];
          const Icon = config.icon;
          return (
            <div
              key={risk.id}
              className={cn("flex items-start gap-3 p-3 rounded-lg", config.bg)}
            >
              <Icon className={cn("h-5 w-5 mt-0.5 shrink-0", config.color)} />
              <div>
                <p className="font-medium text-sm">{risk.label}</p>
                <p className="text-xs text-muted-foreground">{risk.description}</p>
              </div>
            </div>
          );
        })}
        {clear.length > 0 && (
          <p className="text-sm text-muted-foreground pt-2">
            ✅ {clear.length} 项风险检查通过
          </p>
        )}
      </CardContent>
    </Card>
  );
}
```

---

## Task 7: AI 分析展示

**Files:**
- Create: `frontend/src/components/analysis/ai-analysis.tsx`

使用 Markdown 渲染器展示 AI 生成的定性分析报告，附带"巴菲特会怎么看？"标题和特殊样式。

---

## Task 8: 分析页面组装

**Files:**
- Modify: `frontend/src/app/analysis/page.tsx`

**Step 1: 组装完整的分析仪表盘**

页面布局（参照设计文档）：
1. 顶部：搜索框 + 公司概览条
2. 第一行：ScoreCard（左）+ AI 分析（右）
3. 第二行：MoatRadar + FinancialChart + ValuationPanel
4. 第三行：管理层评估 + RiskFactors
5. 底部：AI 深度对话入口

状态管理：
- `ticker` — 当前分析的公司
- `report` — 分析报告数据
- `isAnalyzing` — 分析进行中（显示 loading）

---

## Task 9: 提交

```bash
git add .
git commit -m "feat: phase 19 - analysis dashboard frontend with charts, scores, risks, and AI analysis"
```

---

## Review 检查清单

- [ ] 搜索输入后触发分析，有 loading 状态
- [ ] 四维评分进度条颜色正确（绿/黄/橙/红）
- [ ] 护城河雷达图数据正确渲染
- [ ] 财务趋势图可切换指标
- [ ] 估值面板清晰展示安全边际
- [ ] 风险清单正确区分触发/未触发
- [ ] AI 分析 Markdown 渲染正确
- [ ] 布局与设计文档页面设计一致
- [ ] 骨架屏加载效果正常
