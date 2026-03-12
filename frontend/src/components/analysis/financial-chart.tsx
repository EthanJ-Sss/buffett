"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

interface FinancialData {
  date: string;
  revenue?: number;
  netIncome?: number;
  roe?: number;
  netMargin?: number;
  grossMargin?: number;
  debtToEquity?: number;
  freeCashFlow?: number;
}

interface FinancialChartProps {
  data: FinancialData[];
}

function formatLargeNumber(value: number): string {
  const abs = Math.abs(value);
  if (abs >= 1e12) return `${(value / 1e12).toFixed(1)}万亿`;
  if (abs >= 1e8) return `${(value / 1e8).toFixed(0)}亿`;
  if (abs >= 1e4) return `${(value / 1e4).toFixed(0)}万`;
  return value.toFixed(0);
}

function formatPercent(value: number): string {
  return `${value.toFixed(1)}%`;
}

function formatRatio(value: number): string {
  return value.toFixed(2);
}

export function FinancialChart({ data }: FinancialChartProps) {
  if (!data || data.length === 0) {
    console.warn("%c[FinancialChart] 无数据 — data 为空或 length=0", "color: #E67E22; font-weight: bold");
    return (
      <Card>
        <CardHeader>
          <CardTitle className="font-serif">财务趋势</CardTitle>
        </CardHeader>
        <CardContent className="h-[300px] flex items-center justify-center text-muted-foreground">
          暂无历史财务数据
        </CardContent>
      </Card>
    );
  }

  const hasGrowthData = data.some((d) => d.revenue != null || d.netIncome != null);
  const hasProfitData = data.some((d) => d.roe != null || d.netMargin != null);
  const hasHealthData = data.some((d) => d.debtToEquity != null);

  console.group("%c[FinancialChart] 渲染", "color: #16A085");
  console.log(`数据年数: ${data.length}, 年份范围: ${data[0]?.date} ~ ${data[data.length - 1]?.date}`);
  console.log(`Tab 数据可用: 增长性=${hasGrowthData ? "✓" : "✗"}, 盈利能力=${hasProfitData ? "✓" : "✗"}, 财务健康=${hasHealthData ? "✓" : "✗"}`);
  if (!hasProfitData) console.warn("  盈利能力 Tab 将为空 — 所有 roe/netMargin 均为 null");
  if (!hasHealthData) console.warn("  财务健康 Tab 将为空 — 所有 debtToEquity 均为 null");
  console.table(data);
  console.groupEnd();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-serif">财务趋势 ({data.length}年)</CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="growth">
          <TabsList className="mb-4">
            <TabsTrigger value="growth">增长性</TabsTrigger>
            <TabsTrigger value="profitability">盈利能力</TabsTrigger>
            <TabsTrigger value="health">财务健康</TabsTrigger>
          </TabsList>

          <TabsContent value="growth" className="h-[300px] w-full min-h-[300px]">
            {hasGrowthData ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={formatLargeNumber} width={70} />
                  <Tooltip formatter={(value: number) => formatLargeNumber(value)} />
                  <Legend />
                  <Line type="monotone" dataKey="revenue" name="收入" stroke="#8884d8" connectNulls />
                  <Line type="monotone" dataKey="netIncome" name="净利润" stroke="#82ca9d" connectNulls />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-muted-foreground">
                暂无收入/净利润历史数据
              </div>
            )}
          </TabsContent>

          <TabsContent value="profitability" className="h-[300px] w-full min-h-[300px]">
            {hasProfitData ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={formatPercent} width={60} />
                  <Tooltip formatter={(value: number) => formatPercent(value)} />
                  <Legend />
                  <Line type="monotone" dataKey="roe" name="ROE (%)" stroke="#ffc658" connectNulls />
                  <Line type="monotone" dataKey="netMargin" name="净利率 (%)" stroke="#8884d8" connectNulls />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-muted-foreground">
                暂无盈利能力历史数据
              </div>
            )}
          </TabsContent>

          <TabsContent value="health" className="h-[300px] w-full min-h-[300px]">
            {hasHealthData ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={formatRatio} width={50} />
                  <Tooltip formatter={(value: number) => formatRatio(value)} />
                  <Legend />
                  <Line type="monotone" dataKey="debtToEquity" name="负债/权益" stroke="#ff7300" connectNulls />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-muted-foreground">
                暂无财务健康历史数据
              </div>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
