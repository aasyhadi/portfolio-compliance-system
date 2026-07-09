from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_NAME, APP_ENV
from app.database import Base, engine
from app.models import report_history_model
from app.routers.holdings_router import router as holdings_router
from app.routers.report_router import router as report_router


app = FastAPI(
    title=APP_NAME,
    version="1.0.0",
    description="Portfolio Compliance & Risk Reporting System"
)

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(holdings_router)
app.include_router(report_router)


@app.get("/")
def root():
    return {
        "app": APP_NAME,
        "environment": APP_ENV,
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }