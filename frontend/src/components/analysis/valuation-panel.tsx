"use client";

import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, ReferenceLine
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface ValuationResult {
  method: string;
  label: string;
  intrinsic_value_per_share: number;
  margin_of_safety: number | null;
  verdict: string;
}

interface ValuationPanelProps {
  currentPrice: number;
  valuations: ValuationResult[];
}

export function ValuationPanel({ currentPrice, valuations }: ValuationPanelProps) {
  console.group("%c[ValuationPanel] 渲染", "color: #8E44AD");
  console.log("当前股价:", currentPrice);
  console.log("估值方法数:", valuations.length);
  valuations.forEach((v) => {
    const hasNull = v.margin_of_safety == null || v.intrinsic_value_per_share == null;
    console.log(
      `  [${v.method}] ${v.label}: 内在价值=${v.intrinsic_value_per_share}, 安全边际=${v.margin_of_safety}%, 判断=${v.verdict}${hasNull ? " ⚠️ 含null" : ""}`
    );
  });
  console.groupEnd();

  const validValuations = valuations.filter(
    (v) => v.intrinsic_value_per_share != null && v.intrinsic_value_per_share > 0
  );

  const data = validValuations.map((v) => ({
    name: v.label,
    value: v.intrinsic_value_per_share,
    current: currentPrice,
  }));

  const overallVerdict = validValuations.some((v) => v.verdict === "undervalued")
    ? "undervalued"
    : validValuations.every((v) => v.verdict === "overvalued")
      ? "overvalued"
      : "fairly_valued";

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="font-serif">内在价值估算</CardTitle>
        <Badge variant={
          overallVerdict === "undervalued" ? "default" : 
          overallVerdict === "overvalued" ? "destructive" : "secondary"
        }>
          {overallVerdict === "undervalued" ? "低估" : 
           overallVerdict === "overvalued" ? "高估" : "合理"}
        </Badge>
      </CardHeader>
      <CardContent>
        <div className="h-[300px] w-full min-h-[300px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="name" type="category" width={100} />
              <Tooltip />
              <Legend />
              <ReferenceLine x={currentPrice} stroke="red" label="当前股价" />
              <Bar dataKey="value" name="内在价值" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-4 space-y-2">
          {valuations.map((v) => (
            <div key={v.method} className="flex justify-between text-sm">
              <span>{v.label}</span>
              {v.margin_of_safety != null ? (
                <span className={v.margin_of_safety >= 0 ? "text-green-600" : "text-red-600"}>
                  安全边际: {v.margin_of_safety.toFixed(1)}%
                </span>
              ) : (
                <span className="text-muted-foreground">N/A</span>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
