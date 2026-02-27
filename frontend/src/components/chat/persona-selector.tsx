"use client";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

interface PersonaSelectorProps {
  value: "buffett" | "munger";
  onChange: (persona: "buffett" | "munger") => void;
}

const personas = [
  {
    id: "buffett" as const,
    label: "巴菲特模式",
    description: "友善、幽默、善用比喻",
    initials: "WB",
  },
  {
    id: "munger" as const,
    label: "芒格模式",
    description: "直率、犀利、多学科思维",
    initials: "CM",
  },
];

export function PersonaSelector({ value, onChange }: PersonaSelectorProps) {
  return (
    <div className="flex gap-2">
      {personas.map((p) => (
        <Button
          key={p.id}
          variant={value === p.id ? "default" : "outline"}
          size="sm"
          className={cn(
            value === p.id && "bg-berkshire-blue hover:bg-berkshire-blue/90"
          )}
          onClick={() => onChange(p.id)}
        >
          <span className="font-bold mr-1">{p.initials}</span>
          {p.label}
        </Button>
      ))}
    </div>
  );
}
