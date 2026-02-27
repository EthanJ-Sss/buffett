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
