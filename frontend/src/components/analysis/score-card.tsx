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
