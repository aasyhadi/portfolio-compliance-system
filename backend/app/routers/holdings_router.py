from fastapi import APIRouter, HTTPException

from app.services.holdings_loader import load_holdings_csv

router = APIRouter(
    prefix="/api/holdings",
    tags=["Holdings"]
)


@router.get("/sample")
def get_sample_holdings():
    try:
        file_path = "../data/sample_holdings.csv"
        result = load_holdings_csv(file_path)
        return {
            "message": "Holdings berhasil dibaca",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))