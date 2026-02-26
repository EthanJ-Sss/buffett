# Phase 11: 前端布局与导航系统

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建前端的整体布局框架，包括侧边栏导航、顶栏、主题切换（深色/浅色），以及设计文档中定义的 UI 风格系统。

**预估时间:** 1天

**依赖:** Phase 1（前端脚手架）

---

## 交付物

- [x] 全局布局组件（Sidebar + Header + Main Content）完成
- [x] 路由系统配置（首页/学习/对话/分析/设置）完成
- [x] 深色/浅色主题切换完成
- [x] 设计系统（配色、字体、间距）配置完成
- [x] 响应式布局支持

---

## Task 1: 设计系统配置

**Files:**
- Modify: `frontend/tailwind.config.ts`
- Modify: `frontend/src/app/globals.css`

**Step 1: 配置 Tailwind 主题**

```typescript
// frontend/tailwind.config.ts
// 在 theme.extend 中添加：
{
  colors: {
    berkshire: {
      blue: '#1a365d',
      'blue-light': '#2a4a7f',
      gold: '#d4a843',
      'gold-light': '#e5c472',
    },
  },
  fontFamily: {
    serif: ['Georgia', 'Cambria', '"Times New Roman"', 'serif'],
    sans: ['Inter', '-apple-system', 'sans-serif'],
  },
}
```

**Step 2: 配置 CSS 变量（深色/浅色）**

```css
/* frontend/src/app/globals.css */
/* 在 :root 中添加伯克希尔主题色 */
:root {
  --berkshire-blue: 213 56% 23%;
  --berkshire-gold: 41 63% 55%;
}

.dark {
  --berkshire-blue: 213 56% 35%;
  --berkshire-gold: 41 63% 65%;
}
```

---

## Task 2: 全局布局组件

**Files:**
- Create: `frontend/src/components/layout/sidebar.tsx`
- Create: `frontend/src/components/layout/header.tsx`
- Create: `frontend/src/components/layout/app-layout.tsx`
- Create: `frontend/src/components/layout/theme-toggle.tsx`

**Step 1: 创建 `sidebar.tsx`**

```tsx
// frontend/src/components/layout/sidebar.tsx
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BookOpen, MessageSquare, BarChart3, Settings } from "lucide-react";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/learn", label: "投资理论", icon: BookOpen },
  { href: "/chat", label: "投资建议", icon: MessageSquare },
  { href: "/analysis", label: "公司分析", icon: BarChart3 },
  { href: "/settings", label: "设置", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 border-r bg-card flex flex-col h-screen sticky top-0">
      <div className="p-6 border-b">
        <Link href="/" className="flex items-center gap-2">
          <span className="text-xl font-serif font-bold text-berkshire-blue dark:text-berkshire-gold">
            B&M Simulator
          </span>
        </Link>
        <p className="text-xs text-muted-foreground mt-1">
          巴菲特 & 芒格投资模拟器
        </p>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors",
                isActive
                  ? "bg-berkshire-blue text-white"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t text-xs text-muted-foreground">
        <p>教育模拟工具，不构成投资建议</p>
      </div>
    </aside>
  );
}
```

**Step 2: 创建 `header.tsx`**

```tsx
// frontend/src/components/layout/header.tsx
"use client";

import { ThemeToggle } from "./theme-toggle";

interface HeaderProps {
  title?: string;
}

export function Header({ title }: HeaderProps) {
  return (
    <header className="h-14 border-b bg-card/80 backdrop-blur-sm sticky top-0 z-10 flex items-center justify-between px-6">
      <h1 className="text-lg font-serif font-semibold">
        {title || "巴菲特 & 芒格投资模拟器"}
      </h1>
      <div className="flex items-center gap-4">
        <ThemeToggle />
      </div>
    </header>
  );
}
```

**Step 3: 创建 `theme-toggle.tsx`**

```tsx
// frontend/src/components/layout/theme-toggle.tsx
"use client";

import { useTheme } from "next-themes";
import { Moon, Sun } from "lucide-react";
import { Button } from "@/components/ui/button";

export function ThemeToggle() {
  const { theme, setTheme } = useTheme();

  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
    >
      <Sun className="h-4 w-4 rotate-0 scale-100 transition-all dark:-rotate-90 dark:scale-0" />
      <Moon className="absolute h-4 w-4 rotate-90 scale-0 transition-all dark:rotate-0 dark:scale-100" />
      <span className="sr-only">切换主题</span>
    </Button>
  );
}
```

**Step 4: 创建 `app-layout.tsx`**

```tsx
// frontend/src/components/layout/app-layout.tsx
import { Sidebar } from "./sidebar";
import { Header } from "./header";

interface AppLayoutProps {
  children: React.ReactNode;
  title?: string;
}

export function AppLayout({ children, title }: AppLayoutProps) {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Header title={title} />
        <main className="flex-1 p-6">{children}</main>
      </div>
    </div>
  );
}
```

---

## Task 3: 安装 next-themes 和更新 Layout

**Step 1: 安装 next-themes**

```bash
cd frontend
npm install next-themes
```

**Step 2: 创建 ThemeProvider**

```tsx
// frontend/src/components/layout/theme-provider.tsx
"use client";

import { ThemeProvider as NextThemesProvider } from "next-themes";

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  return (
    <NextThemesProvider
      attribute="class"
      defaultTheme="light"
      enableSystem
      disableTransitionOnChange
    >
      {children}
    </NextThemesProvider>
  );
}
```

**Step 3: 更新 `frontend/src/app/layout.tsx`**

```tsx
// frontend/src/app/layout.tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { ThemeProvider } from "@/components/layout/theme-provider";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "巴菲特 & 芒格投资模拟器",
  description: "基于 LLM 的巴菲特&芒格投资模拟器",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN" suppressHydrationWarning>
      <body className={inter.className}>
        <ThemeProvider>{children}</ThemeProvider>
      </body>
    </html>
  );
}
```

---

## Task 4: 页面路由

**Files:**
- Modify: `frontend/src/app/page.tsx`（首页）
- Create: `frontend/src/app/learn/page.tsx`
- Create: `frontend/src/app/chat/page.tsx`
- Create: `frontend/src/app/analysis/page.tsx`
- Create: `frontend/src/app/settings/page.tsx`

**Step 1: 首页**

```tsx
// frontend/src/app/page.tsx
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
```

**Step 2-5: 创建其他页面占位**

每个页面使用 `AppLayout` 包裹，展示标题和简要说明，具体内容在后续 Phase 实现。

---

## Task 5: 提交

```bash
git add .
git commit -m "feat: phase 11 - frontend layout with sidebar, theme toggle, and routing"
```

---

## Review 检查清单

- [ ] 侧边栏导航高亮当前路由
- [ ] 深色/浅色主题切换正常
- [ ] 伯克希尔蓝和金色配色正确
- [ ] 衬线体标题 + 无衬线正文字体
- [ ] 所有路由页面可访问
- [ ] 响应式布局在不同屏幕尺寸下正常
- [ ] 首页语录展示样式美观
