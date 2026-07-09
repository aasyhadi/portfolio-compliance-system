from app.services.holdings_loader import load_holdings_csv
from app.services.compliance_engine import (
    get_status,
    get_firm_config,
    format_utilization,
)


LIQUID_ASSET_CLASSES = [
    "Singapore Government Securities",
    "MAS Bills",
    "Cash & Cash Equivalents",
]


def calculate_liquidity_check(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]
    total_nav = data["total_nav"]

    liquid_value = 0

    for item in holdings:
        if item["asset_class"] in LIQUID_ASSET_CLASSES:
            liquid_value += item["market_value_sgd"]

    liquid_percent = (liquid_value / total_nav) * 100 if total_nav > 0 else 0

    return {
        "section": "Liquidity",
        "metric": "Liquid Assets Ratio",
        "value": round(liquid_percent, 2),
        "limit": "≥ 25%",
        "utilization": format_utilization(liquid_percent, config),
        "status": get_status(value=liquid_percent, min_value=25),
        "source": "sample_holdings.csv"
    }


def calculate_modified_duration(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]
    total_nav = data["total_nav"]

    weighted_duration = 0

    for item in holdings:
        weight = item["market_value_sgd"] / total_nav if total_nav > 0 else 0
        weighted_duration += weight * item["modified_duration"]

    return {
        "section": "Market Risk",
        "metric": "Portfolio Modified Duration",
        "value": round(weighted_duration, 2),
        "limit": "2.0 - 6.5 years",
        "utilization": f"{round(weighted_duration, 2)} years",
        "status": get_status(value=weighted_duration, min_value=2.0, max_value=6.5),
        "source": "sample_holdings.csv"
    }


def calculate_dv01(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]

    total_dv01 = 0

    for item in holdings:
        market_value = item["market_value_sgd"]
        duration = item["modified_duration"]

        # Simple DV01 formula:
        # DV01 = market value × modified duration × 0.0001
        total_dv01 += market_value * duration * 0.0001

    utilization_percent = (total_dv01 / 85000) * 100

    return {
        "section": "Market Risk",
        "metric": "Portfolio DV01",
        "value": round(total_dv01, 2),
        "limit": "≤ SGD 85,000 / bp",
        "utilization": format_utilization(utilization_percent, config),
        "status": get_status(value=total_dv01, max_value=85000),
        "source": "sample_holdings.csv"
    }


def calculate_risk_checks(file_path: str, firm: str = "A"):
    return [
        calculate_liquidity_check(file_path, firm),
        calculate_modified_duration(file_path, firm),
        calculate_dv01(file_path, firm),
    ]