"use client";

import { forwardRef } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  ResponsiveContainer, Tooltip, LineChart, Line, XAxis, YAxis,
  CartesianGrid, Legend, BarChart, Bar, ReferenceLine,
} from "recharts";

interface PDFReportProps {
  report: any;
  financialData: any[];
}

function formatLargeNumber(value: number): string {
  const abs = Math.abs(value);
  if (abs >= 1e12) return `${(value / 1e12).toFixed(1)}万亿`;
  if (abs >= 1e8) return `${(value / 1e8).toFixed(0)}亿`;
  if (abs >= 1e4) return `${(value / 1e4).toFixed(0)}万`;
  return value.toFixed(0);
}

function scoreColorHex(score: number): string {
  if (score >= 80) return "#22c55e";
  if (score >= 60) return "#eab308";
  if (score >= 40) return "#f97316";
  return "#ef4444";
}

function verdictLabel(verdict: string): string {
  if (verdict === "undervalued") return "低估";
  if (verdict === "overvalued") return "高估";
  if (verdict === "fairly_valued") return "合理";
  return verdict;
}

function levelLabel(level: string): string {
  const map: Record<string, string> = {
    excellent: "优秀", good: "良好", average: "一般", poor: "较差", terrible: "很差",
  };
  return map[level] || level;
}

function severityLabel(severity: string): string {
  const map: Record<string, string> = {
    critical: "严重", high: "高", medium: "中", low: "低",
  };
  return map[severity] || severity;
}

export const PDFReport = forwardRef<HTMLDivElement, PDFReportProps>(
  ({ report, financialData }, ref) => {
    const scores = report.scores;
    const valuation = report.valuation;
    const risks = report.risks || [];
    const triggeredRisks = risks.filter((r: any) => r.triggered);

    const radarData = scores.dimensions.map((d: any) => ({
      subject: d.label,
      score: d.score,
    }));

    const validValuations = (valuation?.valuations || []).filter(
      (v: any) => v.intrinsic_value_per_share != null && v.intrinsic_value_per_share > 0
    );
    const chartValuationData = validValuations.map((v: any) => ({
      name: v.label,
      value: v.intrinsic_value_per_share,
    }));

    const hasGrowthData = financialData.some((d: any) => d.revenue != null || d.netIncome != null);
    const hasProfitData = financialData.some((d: any) => d.roe != null || d.netMargin != null);
    const hasHealthData = financialData.some((d: any) => d.debtToEquity != null);

    return (
      <div
        ref={ref}
        style={{
          width: 794,
          backgroundColor: "#ffffff",
          color: "#1a1a1a",
          fontFamily: "system-ui, -apple-system, sans-serif",
          fontSize: 14,
          lineHeight: 1.6,
          padding: "40px 50px",
        }}
      >
        {/* ══════ Cover Section ══════ */}
        <div style={{ textAlign: "center", paddingTop: 60, paddingBottom: 40 }}>
          <div style={{ fontSize: 12, color: "#6b7280", letterSpacing: 2, textTransform: "uppercase", marginBottom: 20 }}>
            巴菲特-芒格投资分析报告
          </div>
          <h1 style={{ fontSize: 36, fontWeight: 700, margin: "0 0 8px 0", color: "#1e3a5f" }}>
            {report.company_name}
          </h1>
          <div style={{ fontSize: 16, color: "#6b7280", marginBottom: 30 }}>
            {report.ticker} · {report.quote?.sector} · {report.quote?.industry}
          </div>
          <div style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 16,
            padding: "16px 32px",
            borderRadius: 12,
            border: "2px solid #e5e7eb",
            backgroundColor: "#f9fafb",
          }}>
            <div>
              <div style={{ fontSize: 12, color: "#6b7280" }}>综合评分</div>
              <div style={{ fontSize: 42, fontWeight: 700, color: scoreColorHex(scores.overall_score) }}>
                {scores.overall_score.toFixed(0)}
              </div>
            </div>
            <div style={{ width: 1, height: 50, backgroundColor: "#e5e7eb" }} />
            <div>
              <div style={{ fontSize: 12, color: "#6b7280" }}>评级</div>
              <div style={{ fontSize: 20, fontWeight: 600, color: scoreColorHex(scores.overall_score) }}>
                {levelLabel(scores.overall_level)}
              </div>
            </div>
            <div style={{ width: 1, height: 50, backgroundColor: "#e5e7eb" }} />
            <div>
              <div style={{ fontSize: 12, color: "#6b7280" }}>当前股价</div>
              <div style={{ fontSize: 20, fontWeight: 600 }}>
                {report.quote?.price} {report.quote?.currency}
              </div>
            </div>
          </div>
          <div style={{ marginTop: 20, fontSize: 12, color: "#9ca3af" }}>
            市值: {report.quote?.market_cap ? formatLargeNumber(report.quote.market_cap) : "N/A"}
            {" · "}PE: {report.quote?.pe_ratio?.toFixed(1) ?? "N/A"}
            {" · "}PB: {report.quote?.pb_ratio?.toFixed(1) ?? "N/A"}
          </div>
          <div style={{ marginTop: 8, fontSize: 12, color: "#9ca3af" }}>
            生成时间: {new Date(report.created_at).toLocaleString("zh-CN")}
          </div>
        </div>

        {/* ══════ Page Break: Scoring Details ══════ */}
        <div className="pdf-page-break" />

        <SectionTitle title="四维评分详情" />
        <div style={{ display: "flex", gap: 24, marginBottom: 24 }}>
          {/* Dimension Details */}
          <div style={{ flex: 1 }}>
            {scores.dimensions.map((dim: any) => (
              <div key={dim.dimension} style={{ marginBottom: 16 }}>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                  <span style={{ fontWeight: 600 }}>{dim.label}</span>
                  <span style={{ fontWeight: 700, color: scoreColorHex(dim.score) }}>
                    {dim.score.toFixed(0)}/100
                  </span>
                </div>
                <div style={{
                  height: 8, backgroundColor: "#f3f4f6", borderRadius: 4, overflow: "hidden",
                }}>
                  <div style={{
                    height: "100%", borderRadius: 4,
                    width: `${dim.score}%`,
                    backgroundColor: scoreColorHex(dim.score),
                  }} />
                </div>
                {dim.criteria && (
                  <div style={{ marginTop: 4 }}>
                    {dim.criteria.map((c: any) => (
                      <div key={c.name} style={{ fontSize: 11, color: "#6b7280", paddingLeft: 8 }}>
                        {c.label}: {c.score?.toFixed(0)}分 — {c.explanation}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {scores.strengths?.length > 0 && (
              <div style={{ marginTop: 8, padding: "8px 12px", backgroundColor: "#f0fdf4", borderRadius: 8, fontSize: 12 }}>
                <strong>优势:</strong> {scores.strengths.join(", ")}
              </div>
            )}
            {scores.weaknesses?.length > 0 && (
              <div style={{ marginTop: 8, padding: "8px 12px", backgroundColor: "#fef2f2", borderRadius: 8, fontSize: 12 }}>
                <strong>弱项:</strong> {scores.weaknesses.join(", ")}
              </div>
            )}
          </div>
          {/* Radar Chart */}
          <div style={{ width: 300, height: 260, flexShrink: 0 }}>
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11 }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />
                <Radar dataKey="score" stroke="#1e3a5f" fill="#1e3a5f" fillOpacity={0.3} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* ══════ Page Break: Financial Charts ══════ */}
        <div className="pdf-page-break" />

        <SectionTitle title={`财务趋势 (${financialData.length}年)`} />
        {financialData.length > 0 ? (
          <div>
            {/* Growth Chart */}
            {hasGrowthData && (
              <div style={{ marginBottom: 24 }}>
                <h4 style={{ fontSize: 13, fontWeight: 600, color: "#374151", marginBottom: 8 }}>增长性 — 收入与净利润</h4>
                <div style={{ height: 220, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={financialData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="date" fontSize={11} />
                      <YAxis tickFormatter={formatLargeNumber} width={70} fontSize={11} />
                      <Tooltip formatter={(value: number) => formatLargeNumber(value)} />
                      <Legend />
                      <Line type="monotone" dataKey="revenue" name="收入" stroke="#8884d8" connectNulls />
                      <Line type="monotone" dataKey="netIncome" name="净利润" stroke="#82ca9d" connectNulls />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
            {/* Profitability Chart */}
            {hasProfitData && (
              <div style={{ marginBottom: 24 }}>
                <h4 style={{ fontSize: 13, fontWeight: 600, color: "#374151", marginBottom: 8 }}>盈利能力 — ROE 与净利率</h4>
                <div style={{ height: 220, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={financialData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="date" fontSize={11} />
                      <YAxis tickFormatter={(v: number) => `${v.toFixed(1)}%`} width={60} fontSize={11} />
                      <Tooltip formatter={(value: number) => `${(value as number).toFixed(1)}%`} />
                      <Legend />
                      <Line type="monotone" dataKey="roe" name="ROE (%)" stroke="#ffc658" connectNulls />
                      <Line type="monotone" dataKey="netMargin" name="净利率 (%)" stroke="#8884d8" connectNulls />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
            {/* Health Chart */}
            {hasHealthData && (
              <div style={{ marginBottom: 24 }}>
                <h4 style={{ fontSize: 13, fontWeight: 600, color: "#374151", marginBottom: 8 }}>财务健康 — 负债/权益比</h4>
                <div style={{ height: 220, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={financialData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="date" fontSize={11} />
                      <YAxis tickFormatter={(v: number) => v.toFixed(2)} width={50} fontSize={11} />
                      <Tooltip formatter={(value: number) => (value as number).toFixed(2)} />
                      <Legend />
                      <Line type="monotone" dataKey="debtToEquity" name="负债/权益" stroke="#ff7300" connectNulls />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div style={{ padding: 40, textAlign: "center", color: "#9ca3af" }}>
            暂无历史财务数据
          </div>
        )}

        {/* ══════ Page Break: Valuation ══════ */}
        <div className="pdf-page-break" />

        <SectionTitle title="内在价值估算" />
        {validValuations.length > 0 ? (
          <div>
            <div style={{ marginBottom: 16 }}>
              <span style={{ fontSize: 13, fontWeight: 600 }}>综合判断: </span>
              <span style={{
                display: "inline-block",
                padding: "2px 12px",
                borderRadius: 4,
                fontSize: 13,
                fontWeight: 600,
                color: "#fff",
                backgroundColor: valuation.overall_verdict === "undervalued" ? "#22c55e"
                  : valuation.overall_verdict === "overvalued" ? "#ef4444" : "#6b7280",
              }}>
                {verdictLabel(valuation.overall_verdict)}
              </span>
              {valuation.average_intrinsic_value != null && (
                <span style={{ marginLeft: 16, fontSize: 13, color: "#6b7280" }}>
                  平均内在价值: {valuation.average_intrinsic_value.toFixed(2)}
                  {" · "}当前股价: {valuation.current_price}
                </span>
              )}
            </div>
            <div style={{ height: 200, width: "100%", marginBottom: 16 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartValuationData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" fontSize={11} />
                  <YAxis dataKey="name" type="category" width={120} fontSize={11} />
                  <Tooltip />
                  <ReferenceLine x={valuation.current_price} stroke="red" label="当前股价" />
                  <Bar dataKey="value" name="内在价值" fill="#8884d8" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <table style={{
              width: "100%", borderCollapse: "collapse", fontSize: 12,
            }}>
              <thead>
                <tr style={{ borderBottom: "2px solid #e5e7eb" }}>
                  <th style={{ textAlign: "left", padding: "6px 8px" }}>估值方法</th>
                  <th style={{ textAlign: "right", padding: "6px 8px" }}>内在价值</th>
                  <th style={{ textAlign: "right", padding: "6px 8px" }}>安全边际</th>
                  <th style={{ textAlign: "right", padding: "6px 8px" }}>判断</th>
                </tr>
              </thead>
              <tbody>
                {(valuation.valuations || []).map((v: any) => (
                  <tr key={v.method} style={{ borderBottom: "1px solid #f3f4f6" }}>
                    <td style={{ padding: "6px 8px" }}>{v.label}</td>
                    <td style={{ textAlign: "right", padding: "6px 8px" }}>
                      {v.intrinsic_value_per_share != null ? v.intrinsic_value_per_share.toFixed(2) : "N/A"}
                    </td>
                    <td style={{
                      textAlign: "right", padding: "6px 8px",
                      color: v.margin_of_safety != null
                        ? (v.margin_of_safety >= 0 ? "#16a34a" : "#dc2626")
                        : "#9ca3af",
                    }}>
                      {v.margin_of_safety != null ? `${v.margin_of_safety.toFixed(1)}%` : "N/A"}
                    </td>
                    <td style={{ textAlign: "right", padding: "6px 8px" }}>
                      {verdictLabel(v.verdict)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div style={{ padding: 40, textAlign: "center", color: "#9ca3af" }}>
            估值数据不足
          </div>
        )}

        {/* ══════ Page Break: Risks ══════ */}
        <div className="pdf-page-break" />

        <SectionTitle title="风险因素" />
        <div style={{ marginBottom: 24 }}>
          {triggeredRisks.length === 0 ? (
            <div style={{
              padding: "12px 16px", backgroundColor: "#f0fdf4", borderRadius: 8,
              color: "#16a34a", fontWeight: 500,
            }}>
              未发现明显风险
            </div>
          ) : (
            triggeredRisks.map((risk: any) => (
              <div key={risk.id} style={{
                display: "flex", gap: 12, padding: "10px 14px", marginBottom: 8,
                borderRadius: 8, borderLeft: `4px solid ${risk.severity === "critical" ? "#dc2626" : risk.severity === "high" ? "#ef4444" : "#eab308"}`,
                backgroundColor: risk.severity === "critical" || risk.severity === "high" ? "#fef2f2" : "#fefce8",
              }}>
                <div>
                  <div style={{ fontWeight: 600, fontSize: 13 }}>
                    {risk.label}
                    <span style={{ marginLeft: 8, fontSize: 11, color: "#9ca3af" }}>
                      [{severityLabel(risk.severity)}]
                    </span>
                  </div>
                  <div style={{ fontSize: 12, color: "#6b7280" }}>{risk.description}</div>
                </div>
              </div>
            ))
          )}
          {risks.filter((r: any) => !r.triggered).length > 0 && (
            <div style={{ fontSize: 12, color: "#6b7280", marginTop: 8 }}>
              {risks.filter((r: any) => !r.triggered).length} 项风险检查通过
            </div>
          )}
        </div>

        {/* ══════ Page Break: AI Analysis ══════ */}
        <div className="pdf-page-break" />

        <SectionTitle title="巴菲特 & 芒格视角 — AI 深度分析" />
        <div
          className="prose prose-sm max-w-none"
          style={{
            fontSize: 13,
            lineHeight: 1.7,
            color: "#374151",
          }}
        >
          {report.ai_analysis ? (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {report.ai_analysis}
            </ReactMarkdown>
          ) : (
            <div style={{ padding: 40, textAlign: "center", color: "#9ca3af" }}>
              AI 分析暂不可用
            </div>
          )}
        </div>

        {/* ══════ Footer ══════ */}
        <div style={{
          marginTop: 40, paddingTop: 16,
          borderTop: "1px solid #e5e7eb",
          fontSize: 10, color: "#9ca3af", textAlign: "center",
        }}>
          <p>本报告由巴菲特-芒格投资分析系统自动生成，仅供参考，不构成投资建议。</p>
          <p>
            {report.company_name} ({report.ticker}) · 生成于 {new Date(report.created_at).toLocaleString("zh-CN")}
            {report.data_is_mock && " · 注意：本报告使用模拟数据"}
          </p>
        </div>
      </div>
    );
  }
);

PDFReport.displayName = "PDFReport";

function SectionTitle({ title }: { title: string }) {
  return (
    <h2 style={{
      fontSize: 18, fontWeight: 700, color: "#1e3a5f",
      paddingBottom: 8, marginBottom: 16,
      borderBottom: "2px solid #1e3a5f",
    }}>
      {title}
    </h2>
  );
}
