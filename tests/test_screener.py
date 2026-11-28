import pytest
import pandas as pd
from .conftest import stub_json, wrap_v2


# ── sentiment ──────────────────────────────────────────────────────────
def test_screener_sentiment_ok(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple Inc.", "score": 0.75},
        {"symbol": "AMZN", "name": "Amazon.com Inc.", "score": -0.2},
    ])
    stub_json(_activate_responses, "GET", "screener/sentiment", payload, params={"market": "S&P 500"})
    data = client.screener.sentiment(market="S&P 500")
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["symbol"] == "AAPL"
    assert data[0]["score"] == 0.75


def test_screener_sentiment_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple Inc.", "score": 0.75},
        {"symbol": "AMZN", "name": "Amazon.com Inc.", "score": -0.2},
    ])
    stub_json(_activate_responses, "GET", "screener/sentiment", payload, params={"market": "S&P 500"})
    df = client.screener.sentiment(market="S&P 500", as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "score"}
    assert df.loc["AAPL", "score"] == 0.75
    assert df.loc["AMZN", "score"] == -0.2


def test_screener_sentiment_requires_market_or_region(client):
    with pytest.raises(ValueError, match="market.*region"):
        client.screener.sentiment(limit=10)


# ── analyst ratings ────────────────────────────────────────────────────
def test_screener_analyst_ratings(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "rating": "Buy"},
        {"symbol": "MSFT", "name": "Microsoft", "rating": "Hold"},
    ])
    stub_json(_activate_responses, "GET", "screener/analyst-ratings", payload, params={"limit": "5"})
    data = client.screener.analyst_ratings(limit=5)
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["rating"] == "Buy"


def test_screener_analyst_ratings_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "rating": "Buy"},
        {"symbol": "MSFT", "name": "Microsoft", "rating": "Hold"},
    ])
    stub_json(_activate_responses, "GET", "screener/analyst-ratings", payload, params={"limit": "5"})
    df = client.screener.analyst_ratings(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "rating"}
    assert df.loc["AAPL", "rating"] == "Buy"
    assert df.loc["MSFT", "rating"] == "Hold"


# ── insider trading ────────────────────────────────────────────────────
def test_screener_insider_trading(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "transactionType": "Sale", "shares": 5000,
         "valueFlag": "price_implausible"},
    ])
    stub_json(_activate_responses, "GET", "screener/insider-trading", payload, params={"limit": "5"})
    data = client.screener.insider_trading(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["transactionType"] == "Sale"
    assert data[0]["valueFlag"] == "price_implausible"


def test_screener_insider_trading_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "transactionType": "Sale", "shares": 5000},
        {"symbol": "TSLA", "name": "Tesla", "transactionType": "Purchase", "shares": 1000},
    ])
    stub_json(_activate_responses, "GET", "screener/insider-trading", payload, params={"limit": "5"})
    df = client.screener.insider_trading(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "transactionType", "shares"}
    assert df.loc["AAPL", "transactionType"] == "Sale"
    assert df.loc["TSLA", "shares"] == 1000


# ── congress house ─────────────────────────────────────────────────────
def test_screener_congress_house(client, _activate_responses):
    payload = wrap_v2([
        {
            "symbol": "AAPL",
            "name": "Apple",
            "politician": "Nancy Pelosi",
            "owner": "SP",
            "amountRaw": "$1,001 - $15,000 *",
            "amountFlag": None,
            "disclosureDate": "2026-02-05",
        },
    ])
    stub_json(_activate_responses, "GET", "screener/congress/house", payload, params={"limit": "5"})
    data = client.screener.congress_house(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["politician"] == "Nancy Pelosi"
    assert data[0]["owner"] == "SP"
    # The bracket was normalized, so the originally filed string survives.
    assert data[0]["amountRaw"] == "$1,001 - $15,000 *"
    assert data[0]["amountFlag"] is None
    assert data[0]["disclosureDate"] == "2026-02-05"


def test_screener_congress_house_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {
            "symbol": "AAPL",
            "name": "Apple",
            "politician": "Nancy Pelosi",
            "owner": "SP",
            "amountRaw": None,
            "amountFlag": None,
            "disclosureDate": "2026-02-05",
        },
        {
            "symbol": "MSFT",
            "name": "Microsoft",
            "politician": "Dan Crenshaw",
            "owner": None,
            "amountRaw": None,
            "amountFlag": "review",
            "disclosureDate": None,
        },
    ])
    stub_json(_activate_responses, "GET", "screener/congress/house", payload, params={"limit": "5"})
    df = client.screener.congress_house(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {
        "name", "politician", "owner", "amountRaw", "amountFlag", "disclosureDate",
    }
    assert df.loc["AAPL", "politician"] == "Nancy Pelosi"
    assert df.loc["AAPL", "owner"] == "SP"
    assert df.loc["AAPL", "disclosureDate"] == "2026-02-05"
    # Un-normalizable amount: the flag survives, amountRaw stays null.
    assert df.loc["MSFT", "amountFlag"] == "review"
    assert pd.isna(df.loc["MSFT", "amountRaw"])
    # Nullable fields (rows a reconcile upload could not fill); JSON null
    # becomes NaN once pandas builds the column.
    assert pd.isna(df.loc["MSFT", "disclosureDate"])
    assert pd.isna(df.loc["MSFT", "owner"])


# ── congress senate ────────────────────────────────────────────────────
def test_screener_congress_senate(client, _activate_responses):
    payload = wrap_v2([
        {
            "symbol": "AAPL",
            "name": "Apple",
            "politician": "John Boozman",
            "owner": "UNKNOWN",
            "amountRaw": "$1,001-15,000",
            "amountFlag": None,
            "disclosureDate": "2026-01-22",
        },
    ])
    stub_json(_activate_responses, "GET", "screener/congress/senate", payload, params={"limit": "5"})
    data = client.screener.congress_senate(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["politician"] == "John Boozman"
    assert data[0]["owner"] == "UNKNOWN"
    # The bracket was normalized, so the originally filed string survives.
    assert data[0]["amountRaw"] == "$1,001-15,000"
    assert data[0]["amountFlag"] is None
    assert data[0]["disclosureDate"] == "2026-01-22"


def test_screener_congress_senate_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {
            "symbol": "AAPL",
            "name": "Apple",
            "politician": "John Boozman",
            "owner": "SELF",
            "amountRaw": None,
            "amountFlag": None,
            "disclosureDate": "2026-01-22",
        },
        {
            "symbol": "NVDA",
            "name": "NVIDIA",
            "politician": "Tommy Tuberville",
            "owner": None,
            "amountRaw": None,
            "amountFlag": "ambiguous",
            "disclosureDate": None,
        },
    ])
    stub_json(_activate_responses, "GET", "screener/congress/senate", payload, params={"limit": "5"})
    df = client.screener.congress_senate(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {
        "name", "politician", "owner", "amountRaw", "amountFlag", "disclosureDate",
    }
    assert df.loc["NVDA", "politician"] == "Tommy Tuberville"
    assert df.loc["AAPL", "owner"] == "SELF"
    assert df.loc["AAPL", "disclosureDate"] == "2026-01-22"
    # Un-normalizable amount: the flag survives, amountRaw stays null.
    assert df.loc["NVDA", "amountFlag"] == "ambiguous"
    assert pd.isna(df.loc["NVDA", "amountRaw"])
    # Nullable fields (rows a reconcile upload could not fill); JSON null
    # becomes NaN once pandas builds the column.
    assert pd.isna(df.loc["NVDA", "disclosureDate"])
    assert pd.isna(df.loc["NVDA", "owner"])


# ── news ───────────────────────────────────────────────────────────────
def test_screener_news(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "headline": "Apple announces new product"},
    ])
    stub_json(_activate_responses, "GET", "screener/news", payload, params={"limit": "5"})
    data = client.screener.news(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["headline"] == "Apple announces new product"


def test_screener_news_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "headline": "Apple news"},
        {"symbol": "AMZN", "name": "Amazon", "headline": "Amazon news"},
    ])
    stub_json(_activate_responses, "GET", "screener/news", payload, params={"limit": "5"})
    df = client.screener.news(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "headline"}
    assert df.loc["AAPL", "headline"] == "Apple news"


# ── put-call ratio ─────────────────────────────────────────────────────
def test_screener_put_call_ratio(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "ratio": 0.85},
    ])
    stub_json(_activate_responses, "GET", "screener/put-call-ratio", payload, params={"limit": "5"})
    data = client.screener.put_call_ratio(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["ratio"] == 0.85


def test_screener_put_call_ratio_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "ratio": 0.85},
        {"symbol": "AMZN", "name": "Amazon", "ratio": 1.2},
    ])
    stub_json(_activate_responses, "GET", "screener/put-call-ratio", payload, params={"limit": "5"})
    df = client.screener.put_call_ratio(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "ratio"}
    assert df.loc["AAPL", "ratio"] == 0.85
    assert df.loc["AMZN", "ratio"] == 1.2


# ── linkedin ───────────────────────────────────────────────────────────
def test_screener_linkedin_requires_market_or_region(client):
    with pytest.raises(ValueError, match="market.*region"):
        client.screener.linkedin(limit=10)


def test_screener_linkedin_ok(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "employeeCount": 150000},
    ])
    stub_json(_activate_responses, "GET", "screener/linkedin", payload, params={"market": "S&P 500"})
    data = client.screener.linkedin(market="S&P 500")
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["employeeCount"] == 150000


def test_screener_linkedin_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "employeeCount": 150000},
        {"symbol": "MSFT", "name": "Microsoft", "employeeCount": 220000},
    ])
    stub_json(_activate_responses, "GET", "screener/linkedin", payload, params={"market": "S&P 500"})
    df = client.screener.linkedin(market="S&P 500", as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "employeeCount"}
    assert df.loc["MSFT", "employeeCount"] == 220000


# ── app ratings ────────────────────────────────────────────────────────
def test_screener_app_ratings_requires_market_or_region(client):
    with pytest.raises(ValueError, match="market.*region"):
        client.screener.app_ratings(limit=10)


def test_screener_app_ratings_ok(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "ios_score": 4.5},
    ])
    stub_json(_activate_responses, "GET", "screener/app-ratings", payload, params={"region": "US"})
    data = client.screener.app_ratings(region="US")
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["ios_score"] == 4.5


def test_screener_app_ratings_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "ios_score": 4.5},
        {"symbol": "AMZN", "name": "Amazon", "ios_score": 3.8},
    ])
    stub_json(_activate_responses, "GET", "screener/app-ratings", payload, params={"region": "US"})
    df = client.screener.app_ratings(region="US", as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "ios_score"}
    assert df.loc["AAPL", "ios_score"] == 4.5
    assert df.loc["AMZN", "ios_score"] == 3.8


# ── predictions daily ─────────────────────────────────────────────────
def test_screener_predictions_daily(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "expectedShortTerm": 0.5},
    ])
    stub_json(_activate_responses, "GET", "screener/predictions/daily", payload, params={"limit": "5"})
    data = client.screener.predictions_daily(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["expectedShortTerm"] == 0.5


def test_screener_predictions_daily_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "expectedShortTerm": 0.5},
        {"symbol": "MSFT", "name": "Microsoft", "expectedShortTerm": 0.3},
    ])
    stub_json(_activate_responses, "GET", "screener/predictions/daily", payload, params={"limit": "5"})
    df = client.screener.predictions_daily(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "expectedShortTerm"}
    assert df.loc["AAPL", "expectedShortTerm"] == 0.5
    assert df.loc["MSFT", "expectedShortTerm"] == 0.3


# ── predictions monthly ───────────────────────────────────────────────
def test_screener_predictions_monthly(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "expectedLongTerm": 1.5},
    ])
    stub_json(_activate_responses, "GET", "screener/predictions/monthly", payload, params={"limit": "5"})
    data = client.screener.predictions_monthly(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["expectedLongTerm"] == 1.5


def test_screener_predictions_monthly_dataframe(client, _activate_responses):
    payload = wrap_v2([
        {"symbol": "AAPL", "name": "Apple", "expectedLongTerm": 1.5},
        {"symbol": "TSLA", "name": "Tesla", "expectedLongTerm": 2.1},
    ])
    stub_json(_activate_responses, "GET", "screener/predictions/monthly", payload, params={"limit": "5"})
    df = client.screener.predictions_monthly(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert set(df.columns) == {"name", "expectedLongTerm"}
    assert df.loc["AAPL", "expectedLongTerm"] == 1.5
    assert df.loc["TSLA", "expectedLongTerm"] == 2.1


# ── government contracts ─────────────────────────────────────────────
def test_screener_government_contracts(client, _activate_responses):
    payload = wrap_v2({
        "data": [
            {"symbol": "LMT", "name": "Lockheed Martin", "awardAmount": 50000000,
             "awardingAgency": "Department of Defense", "startDate": "2025-06-01"},
        ],
        "summary": {"totalContracts": 1, "totalTickers": 1, "totalValue": 50000000},
    })
    stub_json(_activate_responses, "GET", "screener/government-contracts", payload, params={"limit": "5"})
    data = client.screener.government_contracts(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["symbol"] == "LMT"
    assert data[0]["awardAmount"] == 50000000


def test_screener_government_contracts_dataframe(client, _activate_responses):
    payload = wrap_v2({
        "data": [
            {"symbol": "LMT", "name": "Lockheed Martin", "awardAmount": 50000000,
             "awardingAgency": "Department of Defense", "startDate": "2025-06-01"},
            {"symbol": "BA", "name": "Boeing", "awardAmount": 80000000,
             "awardingAgency": "Department of Defense", "startDate": "2025-05-20"},
        ],
        "summary": {"totalContracts": 2, "totalTickers": 2, "totalValue": 130000000},
    })
    stub_json(_activate_responses, "GET", "screener/government-contracts", payload, params={"limit": "5"})
    df = client.screener.government_contracts(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert "awardAmount" in df.columns
    assert df.loc["LMT", "awardAmount"] == 50000000


# ── patent filings ───────────────────────────────────────────────────
def test_screener_patent_filings(client, _activate_responses):
    payload = wrap_v2({
        "data": [
            {"symbol": "AAPL", "name": "Apple Inc.", "patentId": "12345678",
             "patentDate": "2025-06-01", "primaryCpcSection": "G", "numClaims": 20},
        ],
        "summary": {"totalPatents": 1, "totalTickers": 1, "topCpcSections": ["G"]},
    })
    stub_json(_activate_responses, "GET", "screener/patent-filings", payload, params={"limit": "5"})
    data = client.screener.patent_filings(limit=5)
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["symbol"] == "AAPL"
    assert data[0]["numClaims"] == 20


def test_screener_patent_filings_dataframe(client, _activate_responses):
    payload = wrap_v2({
        "data": [
            {"symbol": "AAPL", "name": "Apple Inc.", "patentId": "12345678",
             "patentDate": "2025-06-01", "primaryCpcSection": "G", "numClaims": 20},
            {"symbol": "MSFT", "name": "Microsoft", "patentId": "12345699",
             "patentDate": "2025-05-20", "primaryCpcSection": "G", "numClaims": 18},
        ],
        "summary": {"totalPatents": 2, "totalTickers": 2, "topCpcSections": ["G"]},
    })
    stub_json(_activate_responses, "GET", "screener/patent-filings", payload, params={"limit": "5"})
    df = client.screener.patent_filings(limit=5, as_dataframe=True)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df.index.name == "symbol"
    assert "numClaims" in df.columns
    assert df.loc["AAPL", "numClaims"] == 20
