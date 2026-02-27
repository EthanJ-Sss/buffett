import { Suspense } from "react";
import { notFound } from "next/navigation";
import { knowledgeAPI } from "@/lib/api";
import { CaseStudy } from "@/components/learn/case-study";
import { Loader2 } from "lucide-react";

interface CasePageProps {
  params: {
    caseId: string;
  };
}

export default async function CasePage({ params }: CasePageProps) {
  const { caseId } = params;

  let caseData;
  try {
    caseData = await knowledgeAPI.getCaseDetail(caseId);
  } catch (error) {
    console.error(`Failed to fetch case detail for ${caseId}:`, error);
    notFound();
  }

  if (!caseData) {
    notFound();
  }

  return (
    <Suspense fallback={
      <div className="flex items-center justify-center h-full">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    }>
      <CaseStudy data={caseData} />
    </Suspense>
  );
}
