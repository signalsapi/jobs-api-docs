"""Tests for JobsAPI SDK client."""

import httpx
import pytest
import respx
from jobsapi import (
    AsyncJobsAPI,
    AuthenticationError,
    Company,
    ForbiddenError,
    JobsAPI,
    JobsAPIError,
    NotFoundError,
    PeopleFilters,
    RateLimitError,
    Signal,
    SignalFilters,
)

BASE = "https://api.jobsapi.com"


# --- Client construction ---


def test_client_sets_api_key_header():
    client = JobsAPI(api_key="japi_test123")
    assert client._client.headers["X-API-Key"] == "japi_test123"
    client.close()


def test_client_default_base_url():
    client = JobsAPI(api_key="japi_test")
    assert client._base_url == BASE
    client.close()


def test_client_custom_base_url():
    client = JobsAPI(api_key="japi_test", base_url="https://custom.example.com/")
    assert client._base_url == "https://custom.example.com"
    client.close()


def test_client_context_manager():
    with JobsAPI(api_key="japi_test") as client:
        assert client._client is not None


# --- Error handling ---


@respx.mock
def test_401_raises_authentication_error():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(401, json={"detail": "Invalid API key"})
    )
    with JobsAPI(api_key="bad_key") as client:
        with pytest.raises(AuthenticationError, match="Invalid API key"):
            client.search_signals(SignalFilters())


@respx.mock
def test_403_raises_forbidden_error():
    respx.post(f"{BASE}/api/v1/signals/batch").mock(
        return_value=httpx.Response(403, json={"detail": "Upgrade to Starter"})
    )
    with JobsAPI(api_key="japi_test") as client:
        with pytest.raises(ForbiddenError, match="Upgrade to Starter"):
            client.batch_signals([1, 2, 3])


@respx.mock
def test_404_raises_not_found_error():
    respx.get(f"{BASE}/api/v1/signals/99999").mock(
        return_value=httpx.Response(404, json={"detail": "Not found"})
    )
    with JobsAPI(api_key="japi_test") as client:
        with pytest.raises(NotFoundError):
            client.get_signal(99999)


@respx.mock
def test_429_raises_rate_limit_error_with_retry_after():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(
            429,
            json={"detail": "Rate limit exceeded"},
            headers={"Retry-After": "30"},
        )
    )
    with JobsAPI(api_key="japi_test", max_retries=1) as client:
        with pytest.raises(RateLimitError) as exc_info:
            client.search_signals(SignalFilters())
        assert exc_info.value.retry_after == 30


@respx.mock
def test_500_raises_generic_error():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(500, json={"detail": "Internal error"})
    )
    with JobsAPI(api_key="japi_test") as client:
        with pytest.raises(JobsAPIError):
            client.search_signals(SignalFilters())


# --- Signal search ---


@respx.mock
def test_search_signals():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "signals": [
                    {"id": 1, "title": "Python Developer", "company_name": "Acme"},
                    {"id": 2, "title": "Go Engineer", "company_name": "Corp"},
                ],
                "companies": {
                    "10": {"id": 10, "name": "Acme"},
                    "20": {"id": 20, "name": "Corp"},
                },
                "next_cursor": 2,
                "has_more": True,
                "total_count": 50,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_signals(SignalFilters(skills=["Python"]), limit=2)

    assert result.total_count == 50
    assert len(result.signals) == 2
    assert result.signals[0].title == "Python Developer"
    assert result.has_more is True
    assert result.next_cursor == 2


@respx.mock
def test_search_signals_with_dict_filters():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "signals": [],
                "companies": {},
                "next_cursor": None,
                "has_more": False,
                "total_count": 0,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_signals({"skills": ["Rust"]})

    assert result.total_count == 0


@respx.mock
def test_search_signals_request_body():
    route = respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "signals": [],
                "companies": {},
                "next_cursor": None,
                "has_more": False,
                "total_count": 0,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        client.search_signals(
            SignalFilters(skills=["Python"], signal_countries=["US"]),
            limit=10,
            cursor=5,
            group_by_company=True,
        )

    body = route.calls[0].request.content
    import json

    parsed = json.loads(body)
    assert parsed["filters"]["skills"] == ["Python"]
    assert parsed["filters"]["signal_countries"] == ["US"]
    assert parsed["limit"] == 10
    assert parsed["cursor"] == 5
    assert parsed["group_by_company"] is True


# --- Company search ---


@respx.mock
def test_search_companies():
    respx.post(f"{BASE}/api/v1/companies/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "companies": [
                    {
                        "company": {"id": 1, "name": "Acme"},
                        "signal_count": 12,
                        "latest_signal_at": None,
                        "signals": [],
                    }
                ],
                "total_company_count": 1,
                "offset": 0,
                "has_more": False,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_companies(SignalFilters(skills=["Python"]))

    assert result.total_company_count == 1
    assert result.companies[0].company.name == "Acme"
    assert result.companies[0].signal_count == 12


# --- Company enrich ---


@respx.mock
def test_enrich_company():
    respx.post(f"{BASE}/api/v1/companies/enrich").mock(
        return_value=httpx.Response(
            200,
            json={
                "company": {"id": 1, "name": "Stripe", "domain": "stripe.com", "headcount": 8000},
                "confidence": 95,
                "source": "linkedin",
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.enrich_company(name="Stripe")

    assert result.company.name == "Stripe"
    assert result.confidence == 95


# --- People search ---


@respx.mock
def test_search_people():
    respx.post(f"{BASE}/api/v1/people/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "people": [
                    {
                        "id": 1,
                        "name": "Jane Doe",
                        "title": "CTO",
                        "email": "jane@acme.com",
                        "company_id": 10,
                    }
                ],
                "has_more": False,
                "cached": True,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_people(
            company_id=10,
            filters=PeopleFilters(titles=["CTO"]),
        )

    assert len(result.people) == 1
    assert result.people[0].name == "Jane Doe"


# --- Semantic search ---


@respx.mock
def test_search_semantic_titles():
    respx.post(f"{BASE}/api/v1/semantic-titles/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "results": [
                    {
                        "title": "Python Developer",
                        "similarity": 0.95,
                        "signal_count": 120,
                        "score": 114.0,
                    }
                ],
                "query": "python dev",
                "constraints": {"language": "python", "platform": None, "domain": None},
                "total_filtered": 1,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_semantic_titles("python dev")

    assert result.results[0].title == "Python Developer"
    assert result.constraints.language == "python"


# --- Analytics ---


@respx.mock
def test_aggregate_signals():
    respx.post(f"{BASE}/api/v1/signals/aggregate").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {"source": "linkedin", "country": "US", "count": 500},
                    {"source": "indeed", "country": "UK", "count": 200},
                ],
                "total": 700,
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.aggregate_signals()

    assert result.total == 700
    assert len(result.data) == 2


@respx.mock
def test_timeseries():
    respx.post(f"{BASE}/api/v1/signals/timeseries").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {"date": "2025-01-01", "count": 100},
                    {"date": "2025-01-02", "count": 120},
                ],
                "total": 220,
            },
        )
    )
    from datetime import date

    with JobsAPI(api_key="japi_test") as client:
        result = client.timeseries(
            start_date=date(2025, 1, 1),
            end_date=date(2025, 1, 2),
        )

    assert result.total == 220
    assert len(result.data) == 2


# --- Filter options ---


@respx.mock
def test_filter_options():
    respx.get(f"{BASE}/api/v1/filters/options").mock(
        return_value=httpx.Response(
            200,
            json={
                "sources": ["linkedin", "indeed"],
                "signal_countries": ["US", "UK"],
                "company_countries": ["US"],
                "industries": ["Technology"],
                "skills": ["Python", "Go"],
                "remote_types": ["Remote", "Hybrid"],
                "seniority_levels": ["Senior", "Mid"],
            },
        )
    )
    with JobsAPI(api_key="japi_test") as client:
        result = client.filter_options()

    assert "Python" in result.skills
    assert "linkedin" in result.sources


# --- Async client ---


@pytest.mark.asyncio
@respx.mock
async def test_async_search_signals():
    respx.post(f"{BASE}/api/v1/signals/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "signals": [{"id": 1, "title": "Async Dev"}],
                "companies": {},
                "next_cursor": None,
                "has_more": False,
                "total_count": 1,
            },
        )
    )
    async with AsyncJobsAPI(api_key="japi_test") as client:
        result = await client.search_signals(SignalFilters())

    assert result.signals[0].title == "Async Dev"


# --- Model parsing ---


def test_signal_model_optional_fields():
    signal = Signal(id=1)
    assert signal.title is None
    assert signal.salary_min is None


def test_company_model_optional_fields():
    company = Company(id=1, name="Test")
    assert company.domain is None
    assert company.headcount is None


# --- Rate limit retry ---


@respx.mock
def test_retry_on_429_then_success():
    route = respx.post(f"{BASE}/api/v1/signals/search")
    route.side_effect = [
        httpx.Response(429, json={"detail": "Rate limited"}, headers={"Retry-After": "0"}),
        httpx.Response(
            200,
            json={
                "signals": [],
                "companies": {},
                "next_cursor": None,
                "has_more": False,
                "total_count": 0,
            },
        ),
    ]
    with JobsAPI(api_key="japi_test") as client:
        result = client.search_signals(SignalFilters())

    assert result.total_count == 0
    assert route.call_count == 2
