export interface KnowledgeTopic {
  id: string;
  title: string;
  category: string;
  author: "buffett" | "munger" | "shared";
  summary: string;
  tags: string[];
  related: string[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  persona?: "buffett" | "munger";
  references?: string[];
  timestamp: string;
}

export interface CompanyAnalysis {
  ticker: string;
  name: string;
  overall_score: number;
  business_quality: DimensionScore;
  financial_health: DimensionScore;
  management_quality: DimensionScore;
  valuation: DimensionScore;
}

export interface DimensionScore {
  score: number;
  weight: number;
  details: Record<string, number | string>;
}
