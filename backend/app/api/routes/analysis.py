from fastapi import APIRouter, HTTPException

from app.models.analysis import AnalysisRequest

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


def get_analysis_service():
    try:
        from app.services.analysis_service import AnalysisService
        from app.services.data_service import DataService
        from app.core.llm.client import LLMClient
        from app.core.llm.prompt_engine import PromptEngine
        from app.core.llm.prompt_loader import PromptLoader
        from app.config import settings

        if not hasattr(get_analysis_service, "_instance"):
            data_service = DataService()
            llm_client = LLMClient(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                base_url=settings.openai_base_url if settings.openai_base_url != "https://api.openai.com/v1" else None,
            )
            prompt_loader = PromptLoader(f"{settings.knowledge_base_path}/prompts")
            prompt_engine = PromptEngine(prompt_loader=prompt_loader)
            get_analysis_service._instance = AnalysisService(
                data_service=data_service,
                llm_client=llm_client,
                prompt_engine=prompt_engine,
            )
        return get_analysis_service._instance
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise e


@router.get("/search")
async def search_company(q: str):
    from app.services.data_service import DataService
    service = DataService()
    results = service.search_company(q)
    return {"results": results}


@router.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        service = get_analysis_service()
        report = await service.analyze(request)
        return report
    except Exception as e:
        import logging
        logging.exception(f"Analysis failed for {request.ticker}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{report_id}")
async def get_report(report_id: str):
    service = get_analysis_service()
    report = await service.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.get("/history")
async def get_analysis_history():
    service = get_analysis_service()
    return {"reports": await service.list_reports()}
