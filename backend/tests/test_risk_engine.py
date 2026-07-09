from app.services.risk_engine import calculate_risk_checks


def test_risk_checks():
    result = calculate_risk_checks(
        "../data/sample_holdings.csv"
    )

    assert result is not None
    assert len(result) > 0