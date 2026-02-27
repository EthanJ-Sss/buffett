import { Suspense } from "react";
import { notFound } from "next/navigation";
import { knowledgeAPI } from "@/lib/api";
import { TopicContent } from "@/components/learn/topic-content";
import { Loader2 } from "lucide-react";

interface TopicPageProps {
  params: {
    topicId: string;
  };
}

export default async function TopicPage({ params }: TopicPageProps) {
  const { topicId } = params;

  let topicData;
  try {
    topicData = await knowledgeAPI.getTopicDetail(topicId);
  } catch (error) {
    console.error(`Failed to fetch topic detail for ${topicId}:`, error);
    notFound();
  }

  if (!topicData) {
    notFound();
  }

  return (
    <Suspense fallback={
      <div className="flex items-center justify-center h-full">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    }>
      <TopicContent data={topicData} />
    </Suspense>
  );
}
