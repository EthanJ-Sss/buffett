"use client";

import { useState } from "react";
import { ChevronRight, ChevronDown, FileText } from "lucide-react";
import { cn } from "@/lib/utils";
import { ScrollArea } from "@/components/ui/scroll-area";

interface TreeNode {
  id: string;
  label: string;
  children?: TreeNode[];
  entry_id?: string;
}

interface TopicTreeProps {
  nodes: TreeNode[];
  selectedId?: string;
  onSelect: (id: string) => void;
}

export function TopicTree({ nodes, selectedId, onSelect }: TopicTreeProps) {
  return (
    <ScrollArea className="h-full">
      <div className="p-4 space-y-1">
        {nodes.map((node) => (
          <TreeItem
            key={node.id}
            node={node}
            selectedId={selectedId}
            onSelect={onSelect}
            depth={0}
          />
        ))}
      </div>
    </ScrollArea>
  );
}

function TreeItem({
  node,
  selectedId,
  onSelect,
  depth,
}: {
  node: TreeNode;
  selectedId?: string;
  onSelect: (id: string) => void;
  depth: number;
}) {
  const hasChildren = node.children && node.children.length > 0;
  const isLeaf = node.entry_id != null;
  const isActive = node.entry_id === selectedId;
  const [expanded, setExpanded] = useState(depth < 1 || (hasChildren && isActive));

  return (
    <div>
      <button
        className={cn(
          "w-full flex items-center gap-2 px-2 py-1.5 rounded text-sm transition-colors",
          isActive
            ? "bg-berkshire-blue/10 text-berkshire-blue dark:text-berkshire-gold font-medium"
            : "text-muted-foreground hover:bg-accent",
        )}
        style={{ paddingLeft: `${depth * 16 + 8}px` }}
        onClick={() => {
          if (isLeaf && node.entry_id) {
            onSelect(node.entry_id);
          } else if (hasChildren) {
            setExpanded(!expanded);
          }
        }}
      >
        {hasChildren && !isLeaf && (
          expanded ? <ChevronDown className="h-3 w-3" /> : <ChevronRight className="h-3 w-3" />
        )}
        {isLeaf && <FileText className="h-3 w-3" />}
        <span className="truncate">{node.label}</span>
      </button>
      {expanded && hasChildren && (
        <div>
          {node.children!.map((child) => (
            <TreeItem
              key={child.id}
              node={child}
              selectedId={selectedId}
              onSelect={onSelect}
              depth={depth + 1}
            />
          ))}
        </div>
      )}
    </div>
  );
}
