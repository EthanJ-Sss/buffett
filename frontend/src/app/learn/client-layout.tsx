"use client";

import { usePathname, useRouter } from "next/navigation";
import { TopicTree } from "@/components/learn/topic-tree";
import { TopicTreeNode } from "@/lib/types";

interface ClientLayoutProps {
  topicTree: TopicTreeNode[];
}

export default function ClientLayout({ topicTree }: ClientLayoutProps) {
  const pathname = usePathname();
  const router = useRouter();

  // Extract selected topic ID from pathname
  const selectedId = pathname.split("/").pop();

  const handleSelect = (id: string) => {
    router.push(`/learn/${id}`);
  };

  return (
    <TopicTree
      nodes={topicTree}
      selectedId={selectedId}
      onSelect={handleSelect}
    />
  );
}
