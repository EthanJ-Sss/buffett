import { Suspense } from "react";
import { knowledgeAPI } from "@/lib/api";
import { TopicTree } from "@/components/learn/topic-tree";
import { SearchBar } from "@/components/shared/search-bar";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { Loader2 } from "lucide-react";
import ClientLayout from "./client-layout";

export default async function LearnLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  // Fetch topic tree data on the server
  let topicTree = [];
  try {
    const response = await knowledgeAPI.getTopics();
    topicTree = response.tree;
  } catch (error) {
    console.error("Failed to fetch topic tree:", error);
  }

  return (
    <div className="flex h-[calc(100vh-4rem)] overflow-hidden">
      {/* Sidebar */}
      <aside className="w-80 border-r bg-background flex flex-col shrink-0">
        <div className="p-4 border-b">
          <SearchBar />
        </div>
        <ScrollArea className="flex-1">
          <ClientLayout topicTree={topicTree} />
        </ScrollArea>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto">
        <div className="container py-6 px-4 md:px-8 max-w-5xl mx-auto">
          <Suspense fallback={
            <div className="flex items-center justify-center h-full">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
            </div>
          }>
            {children}
          </Suspense>
        </div>
      </main>
    </div>
  );
}
