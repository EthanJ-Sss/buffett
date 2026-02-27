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
  margin_of_safety: number;
  verdict: string;
}

interface ValuationPanelProps {
  currentPrice: number;
  valuations: ValuationResult[];
}

export function ValuationPanel({ currentPrice, valuations }: ValuationPanelProps) {
  const data = valuations.map(v => ({
    name: v.label,
    value: v.intrinsic_value_per_share,
    current: currentPrice,
  }));

  const overallVerdict = valuations.some(v => v.verdict === "undervalued") 
    ? "undervalued" 
    : valuations.every(v => v.verdict === "overvalued") 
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
        <div className="h-[300px]">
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
              <span className={v.margin_of_safety >= 0 ? "text-green-600" : "text-red-600"}>
                安全边际: {v.margin_of_safety.toFixed(1)}%
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
