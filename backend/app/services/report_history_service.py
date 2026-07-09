from sqlalchemy.orm import Session

from app.models.report_history_model import ReportHistory


def save_report_history(
    db: Session,
    firm: str,
    file_name: str,
    report_type: str,
    summary: dict | None = None
):
    history = ReportHistory(
        firm=firm.upper(),
        file_name=file_name,
        report_type=report_type,
        summary=summary
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history


def get_report_histories(db: Session):
    return (
        db.query(ReportHistory)
        .order_by(ReportHistory.created_at.desc())
        .all()
    )