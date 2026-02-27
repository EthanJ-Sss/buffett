import { AppLayout } from "@/components/layout/app-layout";

export default function AnalysisPage() {
  return (
    <AppLayout title="公司分析仪表盘">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-serif font-bold mb-4">公司分析</h2>
        <p className="text-muted-foreground">
          输入股票代码，使用巴菲特-芒格框架进行量化分析。
        </p>
      </div>
    </AppLayout>
  );
}
