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
  debtToEquity?: number;
}

interface FinancialChartProps {
  data: FinancialData[];
}

export function FinancialChart({ data }: FinancialChartProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="font-serif">财务趋势 (10年)</CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="growth">
          <TabsList className="mb-4">
            <TabsTrigger value="growth">增长性</TabsTrigger>
            <TabsTrigger value="profitability">盈利能力</TabsTrigger>
            <TabsTrigger value="health">财务健康</TabsTrigger>
          </TabsList>
          
          <TabsContent value="growth" className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="revenue" name="收入" stroke="#8884d8" />
                <Line type="monotone" dataKey="netIncome" name="净利润" stroke="#82ca9d" />
              </LineChart>
            </ResponsiveContainer>
          </TabsContent>
          
          <TabsContent value="profitability" className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="roe" name="ROE (%)" stroke="#ffc658" />
              </LineChart>
            </ResponsiveContainer>
          </TabsContent>
          
          <TabsContent value="health" className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="debtToEquity" name="负债/权益" stroke="#ff7300" />
              </LineChart>
            </ResponsiveContainer>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
