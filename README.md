# Portfolio Compliance & Risk Reporting System

Aplikasi backend berbasis FastAPI untuk melakukan pengecekan compliance dan risk terhadap portfolio holdings. Sistem ini membaca data holdings dari CSV, menghitung aturan compliance berdasarkan guideline fund, lalu menghasilkan laporan dalam format JSON dan Excel.

---

# Tech Stack

- Python 3.10+
- FastAPI
- Pandas
- OpenPyXL
- SQLAlchemy
- PostgreSQL
- Docker Compose
- Uvicorn

---

# Fitur Utama

✅ Load holdings dari CSV

✅ Compliance Check

✅ Allocation Limit Check

✅ Aggregate Non-Investment Grade Check

✅ Issuer Concentration Check

✅ Liquidity Check

✅ Duration Check

✅ DV01 Check

✅ Upload Holdings CSV

✅ Generate Excel Report

✅ Report History

✅ PostgreSQL Integration

---

# Struktur Project

```text
portfolio-compliance-system/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   │
│   │   ├── models/
│   │   │   └── report_history_model.py
│   │   │
│   │   ├── routers/
│   │   │   ├── holdings_router.py
│   │   │   └── report_router.py
│   │   │
│   │   ├── services/
│   │   │   ├── holdings_loader.py
│   │   │   ├── compliance_engine.py
│   │   │   ├── risk_engine.py
│   │   │   ├── report_generator.py
│   │   │   └── report_history_service.py
│   │
│   └── requirements.txt
│
├── data/
│   ├── sample_holdings.csv
│   ├── sample_fund_guidelines.pdf
│   └── report_template.xlsx
│
├── uploads/
│   └── holdings/
│
├── reports/
│
├── docker-compose.yml
│
└── README.md
```

---

# Setup Project

## 1. Clone Project

```bash
git clone <repository-url>
cd portfolio-compliance-system
```

---

## 2. Create Virtual Environment

Windows

```bash
python -m venv venv
```

Activate

```bash
venv\Scripts\activate
```

Linux/Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Jalankan PostgreSQL Menggunakan Docker

```bash
docker compose up -d
```

Cek container:

```bash
docker ps
```

Harus muncul:

```text
portfolio_postgres
```

---

## 5. Jalankan FastAPI

Masuk folder backend:

```bash
cd backend
```

Jalankan:

```bash
uvicorn app.main:app --reload
```

---

# Swagger Documentation

```text
http://127.0.0.1:8000/docs
```

---

# Database Configuration

Default database URL:

```python
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/portfolio_db"
```

---

# Docker Compose

```yaml
services:
  postgres:
    image: postgres:16

    container_name: portfolio_postgres

    restart: always

    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: portfolio_db

    ports:
      - "5432:5432"

    volumes:
      - portfolio_postgres_data:/var/lib/postgresql/data

volumes:
  portfolio_postgres_data:
```

---

# API Endpoints

## Health Check

```http
GET /health
```

Response:

```json
{
  "status": "healthy"
}
```

---

## Sample Holdings

```http
GET /api/holdings/sample
```

---

## Compliance Check

Firm A

```http
GET /api/reports/compliance-check?firm=A
```

Firm B

```http
GET /api/reports/compliance-check?firm=B
```

---

## Allocation Check

Firm A

```http
GET /api/reports/allocation-check?firm=A
```

Firm B

```http
GET /api/reports/allocation-check?firm=B
```

---

## Generate Excel Report

Firm A

```http
GET /api/reports/generate-excel?firm=A
```

Firm B

```http
GET /api/reports/generate-excel?firm=B
```

---

## Upload Holdings CSV

Firm A

```http
POST /api/reports/upload-compliance?firm=A
```

Firm B

```http
POST /api/reports/upload-compliance?firm=B
```

Upload file:

```text
sample_holdings.csv
```

---

## Upload CSV dan Generate Excel

Firm A

```http
POST /api/reports/upload-excel?firm=A
```

Firm B

```http
POST /api/reports/upload-excel?firm=B
```

---

## Report History

```http
GET /api/reports/history
```

---

# Compliance Rules

## Asset Allocation

| Asset Class | Limit |
|------------|--------|
| SGS | 20% - 60% |
| MAS Bills | 0% - 40% |
| IG Corporate Bonds | 10% - 50% |
| High Yield | Max 15% |
| Foreign Currency Bonds | Max 20% |
| Structured Credit | Max 10% |
| Cash | Min 5% |

---

## Aggregate Rules

| Rule | Limit |
|--------|--------|
| Aggregate Non-IG | Max 20% |

---

## Concentration Rules

| Rule | Limit |
|--------|--------|
| Single Issuer | Max 8% |
| GRE Issuer | Max 12% |

---

## Risk Rules

| Rule | Limit |
|--------|--------|
| Liquidity | Min 25% |
| Duration | 2.0 - 6.5 Years |
| DV01 | Max SGD 85,000 |

---

# Firm Configuration

## Firm A

```python
{
    "include_fallen_angels_in_non_ig": False,
    "gre_grouping": "issuer_name",
    "utilization_format": "percentage"
}
```

### Expected Result

| Metric | Result |
|----------|----------|
| Cash | BREACH |
| Aggregate Non-IG | OK |
| Largest Corporate | AT LIMIT |
| Largest GRE | OK |
| Liquidity | OK |
| Duration | OK |
| DV01 | OK |

---

## Firm B

```python
{
    "include_fallen_angels_in_non_ig": True,
    "gre_grouping": "parent_issuer",
    "utilization_format": "bps_truncated"
}
```

### Expected Result

| Metric | Result |
|----------|----------|
| Cash | BREACH |
| Aggregate Non-IG | BREACH |
| Largest Corporate | AT LIMIT |
| Largest GRE | BREACH |
| Liquidity | OK |
| Duration | OK |
| DV01 | OK |

---

# Arsitektur Sistem

## Router Layer

Menangani request dan response API.

Contoh:

```text
holdings_router.py
report_router.py
```

---

## Service Layer

Berisi business logic.

Contoh:

```text
holdings_loader.py
compliance_engine.py
risk_engine.py
report_generator.py
```

---

## Database Layer

Mengelola penyimpanan report history.

Contoh:

```text
report_history_model.py
report_history_service.py
```

---

## File Layer

Mengelola:

- CSV Holdings
- Excel Report
- Upload File

---

Ahmad Asyhadi - Software Developer @2026