import { AppLayout } from "@/components/layout/app-layout";

export default function ChatPage() {
  return (
    <AppLayout title="投资建议对话">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-serif font-bold mb-4">AI 投资顾问</h2>
        <p className="text-muted-foreground">
          与模拟的巴菲特或芒格进行对话，获取投资建议。
        </p>
      </div>
    </AppLayout>
  );
}
