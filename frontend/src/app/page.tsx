import { AppLayout } from "@/components/layout/app-layout";
import Link from "next/link";
import { BookOpen, MessageSquare, BarChart3 } from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";

const features = [
  {
    href: "/learn",
    icon: BookOpen,
    title: "投资理论学习中心",
    description: "深入学习巴菲特与芒格的投资哲学、思维模型和经典案例",
  },
  {
    href: "/chat",
    icon: MessageSquare,
    title: "投资建议对话",
    description: "与 AI 模拟的巴菲特或芒格对话，获取投资建议和思路启发",
  },
  {
    href: "/analysis",
    icon: BarChart3,
    title: "公司分析仪表盘",
    description: "用巴菲特-芒格框架量化分析任何上市公司",
  },
];

export default function HomePage() {
  return (
    <AppLayout>
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-serif font-bold mb-4">
            巴菲特 & 芒格投资模拟器
          </h1>
          <p className="text-lg text-muted-foreground">
            站在巨人的肩膀上思考投资
          </p>
        </div>

        <blockquote className="border-l-4 border-berkshire-gold pl-4 mb-12 italic text-muted-foreground">
          <p>"价格是你所付出的，价值是你所得到的。"</p>
          <cite className="text-sm not-italic">— 沃伦·巴菲特, 2008年致股东信</cite>
        </blockquote>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {features.map((feature) => {
            const Icon = feature.icon;
            return (
              <Link key={feature.href} href={feature.href}>
                <Card className="h-full hover:shadow-lg transition-shadow cursor-pointer">
                  <CardHeader>
                    <Icon className="h-8 w-8 text-berkshire-blue dark:text-berkshire-gold mb-2" />
                    <CardTitle className="font-serif">{feature.title}</CardTitle>
                    <CardDescription>{feature.description}</CardDescription>
                  </CardHeader>
                </Card>
              </Link>
            );
          })}
        </div>
      </div>
    </AppLayout>
  );
}
