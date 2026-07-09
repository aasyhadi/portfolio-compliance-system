from app.services.holdings_loader import load_holdings_csv


ALLOCATION_RULES = {
    "Singapore Government Securities": {"min": 20, "max": 60, "limit_text": "20% - 60%"},
    "MAS Bills": {"min": 0, "max": 40, "limit_text": "0% - 40%"},
    "Investment Grade Corporate Bonds": {"min": 10, "max": 50, "limit_text": "10% - 50%"},
    "High Yield Bonds": {"min": 0, "max": 15, "limit_text": "≤ 15%"},
    "Foreign Currency Bonds": {"min": 0, "max": 20, "limit_text": "≤ 20%"},
    "Structured Credit": {"min": 0, "max": 10, "limit_text": "≤ 10%"},
    "Cash & Cash Equivalents": {"min": 5, "max": 25, "limit_text": "5% - 25%"},
}


FIRM_CONFIGS = {
    "A": {
        "include_fallen_angels_in_non_ig": False,
        "gre_grouping": "issuer_name",
        "utilization_format": "percentage",
    },
    "B": {
        "include_fallen_angels_in_non_ig": True,
        "gre_grouping": "parent_issuer",
        "utilization_format": "bps_truncated",
    },
}


INVESTMENT_GRADE_ORDER = {
    "AAA": 1,
    "AA+": 2,
    "AA": 3,
    "AA-": 4,
    "A+": 5,
    "A": 6,
    "A-": 7,
    "BBB+": 8,
    "BBB": 9,
    "BBB-": 10,
    "BB+": 11,
    "BB": 12,
    "BB-": 13,
    "B+": 14,
    "B": 15,
    "B-": 16,
}


def get_firm_config(firm: str):
    firm_key = firm.upper()

    if firm_key not in FIRM_CONFIGS:
        raise ValueError("Firm hanya boleh A atau B")

    return FIRM_CONFIGS[firm_key]


def is_below_investment_grade(rating: str):
    rating = str(rating).strip().upper()

    if rating not in INVESTMENT_GRADE_ORDER:
        return False

    return INVESTMENT_GRADE_ORDER[rating] > INVESTMENT_GRADE_ORDER["BBB-"]


def get_status(value: float, min_value: float | None = None, max_value: float | None = None):
    if min_value is not None and value < min_value:
        return "BREACH"

    if max_value is not None and value > max_value:
        return "BREACH"

    if min_value is not None and value == min_value:
        return "AT LIMIT"

    if max_value is not None and value == max_value:
        return "AT LIMIT"

    return "OK"


def format_utilization(value_percent: float, config: dict):
    if config["utilization_format"] == "bps_truncated":
        bps = int(value_percent * 100)
        return f"{bps} bps"

    return f"{round(value_percent, 1)}%"


def calculate_allocation_check(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]
    total_nav = data["total_nav"]

    exposure_by_asset_class = {}

    for item in holdings:
        asset_class = item["asset_class"]
        market_value = item["market_value_sgd"]
        exposure_by_asset_class[asset_class] = exposure_by_asset_class.get(asset_class, 0) + market_value

    results = []

    for asset_class, rule in ALLOCATION_RULES.items():
        market_value = exposure_by_asset_class.get(asset_class, 0)
        value_percent = (market_value / total_nav) * 100 if total_nav > 0 else 0

        status = get_status(
            value=value_percent,
            min_value=rule["min"],
            max_value=rule["max"]
        )

        results.append({
            "section": "Allocation",
            "metric": asset_class,
            "value": round(value_percent, 2),
            "limit": rule["limit_text"],
            "utilization": format_utilization(value_percent, config),
            "status": status,
            "source": "sample_holdings.csv"
        })

    return {
        "firm": firm.upper(),
        "total_nav": total_nav,
        "results": results
    }


def calculate_aggregate_non_ig(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]
    total_nav = data["total_nav"]

    non_ig_value = 0

    for item in holdings:
        asset_class = item["asset_class"]
        market_value = item["market_value_sgd"]
        credit_rating = item["credit_rating"]
        downgraded_from = item["downgraded_from"]

        is_default_non_ig_asset = asset_class in [
            "High Yield Bonds",
            "Structured Credit"
        ]

        is_fallen_angel = (
            config["include_fallen_angels_in_non_ig"]
            and is_below_investment_grade(credit_rating)
            and str(downgraded_from).strip() not in ["", "nan", "None"]
        )

        if is_default_non_ig_asset or is_fallen_angel:
            non_ig_value += market_value

    value_percent = (non_ig_value / total_nav) * 100 if total_nav > 0 else 0
    status = get_status(value=value_percent, max_value=20)

    return {
        "section": "Aggregate",
        "metric": "Aggregate non-IG exposure",
        "value": round(value_percent, 2),
        "limit": "≤ 20%",
        "utilization": format_utilization(value_percent, config),
        "status": status,
        "source": "sample_holdings.csv"
    }


def calculate_concentration_check(file_path: str, firm: str = "A"):
    config = get_firm_config(firm)

    data = load_holdings_csv(file_path)
    holdings = data["holdings"]
    total_nav = data["total_nav"]

    corporate_exposure = {}
    gre_exposure = {}

    for item in holdings:
        issuer_type = item["issuer_type"]
        issuer_name = item["issuer_name"]
        parent_issuer = item["parent_issuer"]
        market_value = item["market_value_sgd"]

        if issuer_type == "Corporate":
            corporate_exposure[issuer_name] = corporate_exposure.get(issuer_name, 0) + market_value

        if issuer_type == "GRE":
            group_key = issuer_name

            if config["gre_grouping"] == "parent_issuer":
                group_key = parent_issuer if parent_issuer else issuer_name

            gre_exposure[group_key] = gre_exposure.get(group_key, 0) + market_value

    largest_corporate_value = max(corporate_exposure.values()) if corporate_exposure else 0
    largest_gre_value = max(gre_exposure.values()) if gre_exposure else 0

    largest_corporate_percent = (largest_corporate_value / total_nav) * 100
    largest_gre_percent = (largest_gre_value / total_nav) * 100

    return [
        {
            "section": "Concentration",
            "metric": "Largest Single Corporate Issuer",
            "value": round(largest_corporate_percent, 2),
            "limit": "≤ 8%",
            "utilization": format_utilization(largest_corporate_percent, config),
            "status": get_status(value=largest_corporate_percent, max_value=8),
            "source": "sample_holdings.csv"
        },
        {
            "section": "Concentration",
            "metric": "Largest GRE Issuer",
            "value": round(largest_gre_percent, 2),
            "limit": "≤ 12%",
            "utilization": format_utilization(largest_gre_percent, config),
            "status": get_status(value=largest_gre_percent, max_value=12),
            "source": "sample_holdings.csv"
        }
    ]


def calculate_compliance_check(file_path: str, firm: str = "A"):
    from app.services.risk_engine import calculate_risk_checks

    allocation = calculate_allocation_check(file_path, firm)
    aggregate = calculate_aggregate_non_ig(file_path, firm)
    concentration = calculate_concentration_check(file_path, firm)
    risk_checks = calculate_risk_checks(file_path, firm)

    results = []

    results.extend(allocation["results"])
    results.append(aggregate)
    results.extend(concentration)
    results.extend(risk_checks)

    summary = {
        "ok": len([item for item in results if item["status"] == "OK"]),
        "at_limit": len([item for item in results if item["status"] == "AT LIMIT"]),
        "breach": len([item for item in results if item["status"] == "BREACH"]),
        "total": len(results),
    }

    return {
        "firm": firm.upper(),
        "total_nav": allocation["total_nav"],
        "summary": summary,
        "results": results
    }