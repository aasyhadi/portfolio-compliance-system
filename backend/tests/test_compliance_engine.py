from app.services.compliance_engine import calculate_compliance_check


def test_compliance_firm_a():
    result = calculate_compliance_check(
        "../data/sample_holdings.csv",
        "A"
    )

    assert result is not None
    assert "results" in result
    assert len(result["results"]) > 0

def test_firm_a_contains_cash_breach():
    result = calculate_compliance_check(
        "../data/sample_holdings.csv",
        "A"
    )

    statuses = [item["status"] for item in result["results"]]

    assert "BREACH" in statuses
    
def test_compliance_firm_b():
    result = calculate_compliance_check(
        "../data/sample_holdings.csv",
        "B"
    )

    assert result is not None
    assert "results" in result
    assert len(result["results"]) > 0