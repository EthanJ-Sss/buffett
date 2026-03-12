import dataclasses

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
        return dataclasses.asdict(quote)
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
        return dataclasses.asdict(metrics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{ticker}")
async def get_history(ticker: str, period: str = "10y"):
    try:
        service = get_data_service()
        history_data = service.get_history(ticker, period)
        return {"ticker": ticker, "history": history_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/historical-metrics/{ticker}")
async def get_historical_metrics(ticker: str):
    """Get yearly historical financial metrics for trend charts."""
    try:
        service = get_data_service()
        data, is_mock = service.get_historical_metrics(ticker)
        return {"ticker": ticker, "data": data, "is_mock": is_mock}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_company(q: str):
    service = get_data_service()
    results = service.search_company(q)
    return {"results": results}
