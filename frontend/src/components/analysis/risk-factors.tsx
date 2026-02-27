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
  critical: { icon: XCircle, color: "text-red-600", bg: "bg-red-50 dark:bg-red-900/20" },
  high: { icon: AlertTriangle, color: "text-red-500", bg: "bg-red-50 dark:bg-red-900/20" },
  medium: { icon: AlertCircle, color: "text-yellow-500", bg: "bg-yellow-50 dark:bg-yellow-900/20" },
  low: { icon: CheckCircle, color: "text-green-500", bg: "bg-green-50 dark:bg-green-900/20" },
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
        {triggered.length === 0 ? (
          <div className="flex items-center gap-2 text-green-600 p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
            <CheckCircle className="h-5 w-5" />
            <span className="font-medium">未发现明显风险</span>
          </div>
        ) : (
          triggered.map((risk) => {
            const config = severityConfig[risk.severity] || severityConfig.medium;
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
          })
        )}
        {clear.length > 0 && (
          <p className="text-sm text-muted-foreground pt-2">
            ✅ {clear.length} 项风险检查通过
          </p>
        )}
      </CardContent>
    </Card>
  );
}
