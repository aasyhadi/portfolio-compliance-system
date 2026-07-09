from sqlalchemy import Column, Integer, String, DateTime, JSON
from datetime import datetime

from app.database import Base


class ReportHistory(Base):
    __tablename__ = "report_histories"

    id = Column(Integer, primary_key=True, index=True)
    firm = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    report_type = Column(String, nullable=False)
    summary = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)