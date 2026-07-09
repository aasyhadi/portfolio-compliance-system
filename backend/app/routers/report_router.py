from pathlib import Path
import shutil

from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.compliance_engine import (
    calculate_allocation_check,
    calculate_compliance_check,
)
from app.services.report_generator import (
    generate_excel_report,
    generate_excel_report_from_uploaded_file,
)
from app.services.report_history_service import (
    save_report_history,
    get_report_histories,
)

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)

@router.get("/allocation-check")
def get_allocation_check(firm: str = Query("A", description="Firm profile: A or B")):
    try:
        file_path = "../data/sample_holdings.csv"
        result = calculate_allocation_check(file_path, firm)
        return {
            "message": "Allocation check berhasil dihitung",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/compliance-check")
def get_compliance_check(firm: str = Query("A", description="Firm profile: A or B")):
    try:
        file_path = "../data/sample_holdings.csv"
        result = calculate_compliance_check(file_path, firm)
        return {
            "message": "Compliance check berhasil dihitung",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/generate-excel")
def generate_report_excel(
    firm: str = Query("A", description="Firm profile: A or B"),
    db: Session = Depends(get_db)
):
    try:
        file_path = "../data/sample_holdings.csv"
        result = generate_excel_report(file_path, firm)

        save_report_history(
            db=db,
            firm=firm,
            file_name=result["file_name"],
            report_type="SAMPLE_EXCEL_REPORT",
            summary=result["summary"]
        )

        return FileResponse(
            path=result["file_path"],
            filename=result["file_name"],
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload-compliance")
def upload_and_check_compliance(
    firm: str = Query("A", description="Firm profile: A or B"),
    file: UploadFile = File(...)
):
    try:
        if not file.filename.endswith(".csv"):
            raise HTTPException(
                status_code=400,
                detail="File harus berformat CSV"
            )

        upload_dir = Path("../uploads/holdings")
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / file.filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = calculate_compliance_check(str(file_path), firm)

        return {
            "message": "File berhasil diupload dan compliance berhasil dihitung",
            "firm": firm.upper(),
            "uploaded_file": file.filename,
            "data": result
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload-excel")
def upload_and_generate_excel(
    firm: str = Query("A", description="Firm profile: A or B"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        if not file.filename.endswith(".csv"):
            raise HTTPException(
                status_code=400,
                detail="File harus berformat CSV"
            )

        upload_dir = Path("../uploads/holdings")
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / file.filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = generate_excel_report_from_uploaded_file(str(file_path), firm)

        save_report_history(
            db=db,
            firm=firm,
            file_name=result["file_name"],
            report_type="UPLOADED_EXCEL_REPORT",
            summary=result["summary"]
        )

        return FileResponse(
            path=result["file_path"],
            filename=result["file_name"],
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history")
def get_history(db: Session = Depends(get_db)):
    try:
        histories = get_report_histories(db)

        return {
            "message": "Report history berhasil diambil",
            "total": len(histories),
            "data": histories
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))