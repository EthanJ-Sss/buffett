export interface KnowledgeEntry {
  id: string;
  title: string;
  author: "buffett" | "munger" | "both";
  type: "concept" | "principle" | "framework" | "case" | "bio";
  tags: string[];
  summary: string;
  related_concepts: string[];
  difficulty: "beginner" | "intermediate" | "advanced";
  source?: string;
  year?: number;
}

export interface Quote {
  text: string;
  text_cn?: string;
  source: string;
  year?: number;
  tags: string[];
  author: "buffett" | "munger";
}

export interface CaseStudy {
  id: string;
  company: string;
  ticker?: string;
  year: number;
  outcome: "success" | "failure" | "mixed";
  key_lessons: string[];
  summary: string;
  author: "buffett" | "munger";
}

export interface TopicTreeNode {
  id: string;
  label: string;
  children?: TopicTreeNode[];
  entry_id?: string;
}

export interface TopicDetailResponse {
  entry: KnowledgeEntry;
  content: string;
  related_entries: KnowledgeEntry[];
  quotes: Quote[];
}

export interface SearchResultItem {
  entry_id: string;
  title: string;
  summary: string;
  score: number;
  author: string;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
  total: number;
}

export interface QuoteListResponse {
  quotes: Quote[];
  total: number;
}

export interface CaseListResponse {
  cases: CaseStudy[];
  total: number;
}

export interface CaseDetailResponse {
  case: CaseStudy;
  content: string;
}

export interface TimelineEntry {
  year: number;
  decade: string;
  key_themes: string[];
  key_quotes: string[];
  file: string;
}

export interface TimelineResponse {
  entries: TimelineEntry[];
}

export interface MentalModelSummary {
  id: string;
  name: string;
  discipline: string;
  tags: string[];
}

export interface MentalModelListResponse {
  models: MentalModelSummary[];
  total: number;
}

export interface MentalModelDetailResponse {
  id: string;
  name: string;
  discipline: string;
  content: string;
  related_models: string[];
}
