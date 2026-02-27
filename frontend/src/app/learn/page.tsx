import { AppLayout } from "@/components/layout/app-layout";

export default function LearnPage() {
  return (
    <AppLayout title="投资理论学习中心">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-serif font-bold mb-4">学习中心</h2>
        <p className="text-muted-foreground">
          这里将展示巴菲特与芒格的投资哲学、思维模型和经典案例。
        </p>
      </div>
    </AppLayout>
  );
}
