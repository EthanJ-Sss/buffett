"use client";

import { useState, useEffect, useRef } from "react";
import { Search, Loader2, X } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { knowledgeAPI } from "@/lib/api";
import { SearchResultItem } from "@/lib/types";
import { useDebounce } from "@/hooks/use-debounce";
import { cn } from "@/lib/utils";
import { useRouter } from "next/navigation";

interface SearchBarProps {
  className?: string;
  onResultSelect?: (result: SearchResultItem) => void;
}

export function SearchBar({ className, onResultSelect }: SearchBarProps) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const debouncedQuery = useDebounce(query, 300);
  const containerRef = useRef<HTMLDivElement>(null);
  const router = useRouter();

  useEffect(() => {
    const fetchResults = async () => {
      if (!debouncedQuery.trim()) {
        setResults([]);
        return;
      }

      setIsLoading(true);
      try {
        const response = await knowledgeAPI.search(debouncedQuery);
        setResults(response.results);
        setIsOpen(true);
      } catch (error) {
        console.error("Search failed:", error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchResults();
  }, [debouncedQuery]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const handleSelect = (result: SearchResultItem) => {
    setIsOpen(false);
    setQuery("");
    if (onResultSelect) {
      onResultSelect(result);
    } else {
      // Default navigation logic if no handler provided
      // Assuming entry_id can be used for navigation, but we might need to know the type
      // For now, let's assume it's a topic ID
      // If it's a case study, we might need a different route
      // Ideally, the SearchResultItem should have a type or link
      // Since we don't have that yet, let's try to infer or just navigate to /learn/[id]
      router.push(`/learn/${result.entry_id}`);
    }
  };

  return (
    <div ref={containerRef} className={cn("relative w-full max-w-md", className)}>
      <div className="relative">
        <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
        <Input
          placeholder="搜索巴菲特 & 芒格的智慧..."
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            if (e.target.value.trim()) setIsOpen(true);
          }}
          className="pl-8 pr-8"
        />
        {query && (
          <Button
            variant="ghost"
            size="icon"
            className="absolute right-0 top-0 h-9 w-9"
            onClick={() => {
              setQuery("");
              setResults([]);
              setIsOpen(false);
            }}
          >
            <X className="h-4 w-4" />
          </Button>
        )}
      </div>

      {isOpen && (query.trim().length > 0) && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-popover text-popover-foreground border rounded-md shadow-md z-50 overflow-hidden">
          {isLoading ? (
            <div className="p-4 flex justify-center">
              <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : results.length > 0 ? (
            <ScrollArea className="max-h-[300px]">
              <div className="p-1">
                {results.map((result) => (
                  <button
                    key={result.entry_id}
                    className="w-full text-left px-3 py-2 rounded-sm hover:bg-accent hover:text-accent-foreground text-sm"
                    onClick={() => handleSelect(result)}
                  >
                    <div className="font-medium">{result.title}</div>
                    <div className="text-xs text-muted-foreground line-clamp-1">
                      {result.summary}
                    </div>
                  </button>
                ))}
              </div>
            </ScrollArea>
          ) : (
            <div className="p-4 text-center text-sm text-muted-foreground">
              未找到相关内容
            </div>
          )}
        </div>
      )}
    </div>
  );
}
