"use client";

import { ScrollArea } from "@/components/ui/scroll-area";
import { TimelineEntry } from "@/lib/types";
import { cn } from "@/lib/utils";

interface TimelineViewProps {
  entries: TimelineEntry[];
}

export function TimelineView({ entries }: TimelineViewProps) {
  // Sort entries by year descending
  const sortedEntries = [...entries].sort((a, b) => b.year - a.year);

  return (
    <ScrollArea className="h-full pr-4">
      <div className="relative border-l-2 border-muted ml-4 md:ml-8 my-8 space-y-12">
        {sortedEntries.map((entry) => (
          <div key={entry.year} className="relative pl-8 md:pl-12">
            {/* Dot */}
            <div className="absolute -left-[9px] top-1 h-4 w-4 rounded-full border-2 border-background bg-berkshire-blue dark:bg-berkshire-gold ring-4 ring-background" />
            
            {/* Content */}
            <div className="flex flex-col gap-2">
              <div className="flex items-baseline gap-4">
                <span className="text-2xl font-bold font-serif text-berkshire-blue dark:text-berkshire-gold">
                  {entry.year}
                </span>
                <span className="text-sm text-muted-foreground font-medium">
                  {entry.decade}
                </span>
              </div>
              
              <div className="bg-card rounded-lg border p-4 shadow-sm hover:shadow-md transition-shadow">
                <h3 className="font-semibold mb-2 text-lg">关键主题</h3>
                <div className="flex flex-wrap gap-2 mb-4">
                  {(entry.key_themes ?? []).map((theme, i) => (
                    <span
                      key={i}
                      className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 border-transparent bg-secondary text-secondary-foreground hover:bg-secondary/80"
                    >
                      {theme}
                    </span>
                  ))}
                </div>
                
                {(entry.key_quotes ?? []).length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-sm font-medium text-muted-foreground">金句摘录</h4>
                    {entry.key_quotes.map((quote, i) => (
                      <p key={i} className="text-sm italic text-muted-foreground border-l-2 pl-3 border-berkshire-gold/50">
                        "{quote}"
                      </p>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </ScrollArea>
  );
}
