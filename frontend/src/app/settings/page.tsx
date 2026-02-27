import { AppLayout } from "@/components/layout/app-layout";

export default function SettingsPage() {
  return (
    <AppLayout title="设置">
      <div className="max-w-4xl mx-auto">
        <h2 className="text-2xl font-serif font-bold mb-4">系统设置</h2>
        <p className="text-muted-foreground">
          配置 API 密钥、模型参数和其他偏好设置。
        </p>
      </div>
    </AppLayout>
  );
}
