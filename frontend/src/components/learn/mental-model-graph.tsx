"use client";

import { useMemo } from "react";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { MentalModelSummary } from "@/lib/types";

interface MentalModelGraphProps {
  models: MentalModelSummary[];
}

export function MentalModelGraph({ models }: MentalModelGraphProps) {
  const data = useMemo(() => {
    const disciplineCounts: Record<string, number> = {};
    
    models.forEach((model) => {
      const discipline = model.discipline || "其他";
      disciplineCounts[discipline] = (disciplineCounts[discipline] || 0) + 1;
    });

    return Object.entries(disciplineCounts).map(([subject, count]) => ({
      subject,
      count,
      fullMark: Math.max(...Object.values(disciplineCounts)) * 1.2,
    }));
  }, [models]);

  const groupedModels = useMemo(() => {
    const groups: Record<string, MentalModelSummary[]> = {};
    models.forEach((model) => {
      const discipline = model.discipline || "其他";
      if (!groups[discipline]) {
        groups[discipline] = [];
      }
      groups[discipline].push(model);
    });
    return groups;
  }, [models]);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <Card>
        <CardHeader>
          <CardTitle>芒格的多元思维模型体系</CardTitle>
          <CardDescription>跨学科知识分布图</CardDescription>
        </CardHeader>
        <CardContent className="h-[400px]">
          <ResponsiveContainer width="100%" height="100%">
            <RadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
              <PolarGrid stroke="#e5e7eb" />
              <PolarAngleAxis dataKey="subject" tick={{ fill: 'var(--foreground)', fontSize: 12 }} />
              <PolarRadiusAxis angle={30} domain={[0, 'auto']} tick={false} axisLine={false} />
              <Radar
                name="模型数量"
                dataKey="count"
                stroke="var(--berkshire-blue)"
                fill="var(--berkshire-blue)"
                fillOpacity={0.6}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'var(--background)', 
                  borderColor: 'var(--border)',
                  color: 'var(--foreground)'
                }}
              />
            </RadarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>核心模型清单</CardTitle>
          <CardDescription>共收录 {models.length} 个思维模型</CardDescription>
        </CardHeader>
        <CardContent className="max-h-[400px] overflow-y-auto pr-2">
          <div className="space-y-6">
            {Object.entries(groupedModels).map(([discipline, items]) => (
              <div key={discipline}>
                <h3 className="font-semibold mb-3 text-lg flex items-center gap-2">
                  {discipline}
                  <Badge variant="secondary" className="text-xs">
                    {items.length}
                  </Badge>
                </h3>
                <div className="flex flex-wrap gap-2">
                  {items.map((model) => (
                    <Badge 
                      key={model.id} 
                      variant="outline" 
                      className="cursor-pointer hover:bg-accent transition-colors py-1 px-3"
                    >
                      {model.name}
                    </Badge>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
