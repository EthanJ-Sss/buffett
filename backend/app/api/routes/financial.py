from fastapi import APIRouter, HTTPException

from app.services.data_service import DataService

router = APIRouter(prefix="/api/financial", tags=["financial"])


def get_data_service():
    return DataService()


@router.get("/quote/{ticker}")
async def get_quote(ticker: str):
    try:
        service = get_data_service()
        quote = service.get_quote(ticker)
        return quote.__dict__
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Company not found: {str(e)}")


@router.get("/financials/{ticker}")
async def get_financials(ticker: str):
    try:
        service = get_data_service()
        return service.get_financials(ticker)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/{ticker}")
async def get_metrics(ticker: str):
    try:
        service = get_data_service()
        metrics = service.get_key_metrics(ticker)
        return metrics.__dict__
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{ticker}")
async def get_history(ticker: str, period: str = "10y"):
    try:
        service = get_data_service()
        return {"ticker": ticker, "history": service.get_history(ticker, period)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_company(q: str):
    service = get_data_service()
    results = service.search_company(q)
    return {"results": results}
