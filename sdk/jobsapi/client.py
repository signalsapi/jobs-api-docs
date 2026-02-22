"""JobsAPI Python client."""

from __future__ import annotations

import time
from datetime import date

import httpx

from jobsapi.exceptions import (
    AuthenticationError,
    ForbiddenError,
    JobsAPIError,
    NotFoundError,
    RateLimitError,
)
from jobsapi.models import (
    AggregateResponse,
    BatchSearchQuery,
    BatchSearchResponse,
    Company,
    CompanyEnrichResponse,
    CompanySearchResponse,
    FilterImpactResponse,
    FilterOptions,
    PeopleFilters,
    PeopleSearchResponse,
    Person,
    SemanticTitleSearchResponse,
    Signal,
    SignalFilters,
    SignalSearchResponse,
    TimeseriesBySourceCountryResponse,
    TimeseriesResponse,
)

DEFAULT_BASE_URL = "https://api.jobsapi.com"
MAX_RETRIES = 3


def _build_filters_dict(filters: SignalFilters | dict | None) -> dict | None:
    if filters is None:
        return None
    if isinstance(filters, dict):
        return filters
    return filters.model_dump(exclude_none=True)


def _raise_for_status(response: httpx.Response) -> None:
    if response.status_code < 400:
        return

    try:
        body = response.json()
    except Exception:
        body = {"detail": response.text}

    message = body.get("detail", f"HTTP {response.status_code}")

    if response.status_code == 401:
        raise AuthenticationError(message, 401, body)
    if response.status_code == 403:
        raise ForbiddenError(message, 403, body)
    if response.status_code == 404:
        raise NotFoundError(message, 404, body)
    if response.status_code == 429:
        retry_after = response.headers.get("Retry-After")
        raise RateLimitError(
            message,
            retry_after=int(retry_after) if retry_after else None,
            body=body,
        )
    raise JobsAPIError(message, response.status_code, body)


class JobsAPI:
    """Synchronous JobsAPI client.

    Usage:
        client = JobsAPI(api_key="japi_...")
        results = client.search_signals(SignalFilters(skills=["Python"]))
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        max_retries: int = MAX_RETRIES,
    ):
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._client = httpx.Client(
            base_url=self._base_url,
            headers={"X-API-Key": api_key},
            timeout=timeout,
        )

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        url = f"/api/v1/{path}"
        for attempt in range(self._max_retries):
            response = self._client.request(method, url, **kwargs)
            if response.status_code == 429 and attempt < self._max_retries - 1:
                retry_after = int(response.headers.get("Retry-After", "2"))
                time.sleep(min(retry_after, 60))
                continue
            _raise_for_status(response)
            return response
        return response  # unreachable, but satisfies type checker

    def _get(self, path: str, **params) -> httpx.Response:
        return self._request("GET", path, params=params)

    def _post(self, path: str, json: dict | None = None) -> httpx.Response:
        return self._request("POST", path, json=json)

    # --- Signals ---

    def search_signals(
        self,
        filters: SignalFilters | dict,
        *,
        limit: int = 100,
        cursor: int | None = None,
        group_by_company: bool = False,
        signals_per_company: int = 5,
    ) -> SignalSearchResponse:
        """Search for job signals with filters."""
        body: dict = {
            "filters": _build_filters_dict(filters),
            "limit": limit,
            "group_by_company": group_by_company,
            "signals_per_company": signals_per_company,
        }
        if cursor is not None:
            body["cursor"] = cursor
        r = self._post("signals/search", json=body)
        return SignalSearchResponse.model_validate(r.json())

    def get_signal(self, signal_id: int) -> Signal:
        """Get a single signal by ID."""
        r = self._get(f"signals/{signal_id}")
        return Signal.model_validate(r.json())

    def batch_signals(self, ids: list[int]) -> list[Signal]:
        """Get multiple signals by IDs."""
        r = self._post("signals/batch", json={"ids": ids})
        return [Signal.model_validate(s) for s in r.json()["signals"]]

    def batch_search(self, queries: list[BatchSearchQuery | dict]) -> BatchSearchResponse:
        """Run multiple search queries, returning unique signals."""
        raw = []
        for q in queries:
            if isinstance(q, dict):
                raw.append(q)
            else:
                raw.append(q.model_dump(exclude_none=True))
        r = self._post("signals/batch-search", json={"queries": raw})
        return BatchSearchResponse.model_validate(r.json())

    # --- Companies ---

    def search_companies(
        self,
        filters: SignalFilters | dict,
        *,
        sort_by: str = "signal_count",
        sort_order: str = "desc",
        limit: int = 50,
        offset: int = 0,
        signals_per_company: int = 3,
    ) -> CompanySearchResponse:
        """Search companies by their job signals."""
        body: dict = {
            "filters": _build_filters_dict(filters),
            "sort_by": sort_by,
            "sort_order": sort_order,
            "limit": limit,
            "offset": offset,
            "signals_per_company": signals_per_company,
        }
        r = self._post("companies/search", json=body)
        return CompanySearchResponse.model_validate(r.json())

    def get_company(self, company_id: int) -> Company:
        """Get a single company by ID."""
        r = self._get(f"companies/{company_id}")
        return Company.model_validate(r.json())

    def batch_companies(self, ids: list[int]) -> list[Company]:
        """Get multiple companies by IDs."""
        r = self._post("companies/batch", json={"ids": ids})
        return [Company.model_validate(c) for c in r.json()["companies"]]

    def enrich_company(
        self,
        *,
        name: str | None = None,
        domain: str | None = None,
        linkedin_slug: str | None = None,
        company_link: str | None = None,
    ) -> CompanyEnrichResponse:
        """Enrich a company by identifier (name, domain, or LinkedIn)."""
        body = {}
        if name:
            body["name"] = name
        if domain:
            body["domain"] = domain
        if linkedin_slug:
            body["linkedin_slug"] = linkedin_slug
        if company_link:
            body["company_link"] = company_link
        r = self._post("companies/enrich", json=body)
        return CompanyEnrichResponse.model_validate(r.json())

    # --- People ---

    def search_people(
        self,
        company_id: int,
        filters: PeopleFilters | dict | None = None,
        *,
        limit: int = 5,
        exclude_person_ids: list[int] | None = None,
    ) -> PeopleSearchResponse:
        """Search people within a company (Professional plan)."""
        f = _build_filters_dict(filters) if filters else {"require_email": True}
        body: dict = {
            "company_id": company_id,
            "filters": f,
            "limit": limit,
        }
        if exclude_person_ids:
            body["exclude_person_ids"] = exclude_person_ids
        r = self._post("people/search", json=body)
        return PeopleSearchResponse.model_validate(r.json())

    def get_person(self, person_id: int) -> Person:
        """Get a single person by ID."""
        r = self._get(f"people/{person_id}")
        return Person.model_validate(r.json())

    def batch_people(self, ids: list[int]) -> list[Person]:
        """Get multiple people by IDs."""
        r = self._post("people/batch", json={"ids": ids})
        return [Person.model_validate(p) for p in r.json()["people"]]

    # --- Semantic search ---

    def search_semantic_titles(
        self,
        query: str,
        *,
        limit: int = 50,
        exclude_languages: list[str] | None = None,
        exclude_platforms: list[str] | None = None,
        exclude_domains: list[str] | None = None,
    ) -> SemanticTitleSearchResponse:
        """Search job titles semantically."""
        body: dict = {"query": query, "limit": limit}
        if exclude_languages:
            body["exclude_languages"] = exclude_languages
        if exclude_platforms:
            body["exclude_platforms"] = exclude_platforms
        if exclude_domains:
            body["exclude_domains"] = exclude_domains
        r = self._post("semantic-titles/search", json=body)
        return SemanticTitleSearchResponse.model_validate(r.json())

    # --- Analytics ---

    def aggregate_signals(self, filters: SignalFilters | dict | None = None) -> AggregateResponse:
        """Aggregate signals by source and country."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        r = self._post("signals/aggregate", json=body)
        return AggregateResponse.model_validate(r.json())

    def timeseries(
        self,
        filters: SignalFilters | dict | None = None,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> TimeseriesResponse:
        """Get signal count timeseries."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        if start_date:
            body["start_date"] = start_date.isoformat()
        if end_date:
            body["end_date"] = end_date.isoformat()
        r = self._post("signals/timeseries", json=body)
        return TimeseriesResponse.model_validate(r.json())

    def timeseries_by_source_country(
        self,
        filters: SignalFilters | dict | None = None,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> TimeseriesBySourceCountryResponse:
        """Get signal count timeseries broken down by source and country."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        if start_date:
            body["start_date"] = start_date.isoformat()
        if end_date:
            body["end_date"] = end_date.isoformat()
        r = self._post("signals/timeseries_by_source_country", json=body)
        return TimeseriesBySourceCountryResponse.model_validate(r.json())

    def filter_impact(self, filters: SignalFilters | dict) -> FilterImpactResponse:
        """Analyze the impact of each active filter on result count."""
        r = self._post("signals/filter-impact", json={"filters": _build_filters_dict(filters)})
        return FilterImpactResponse.model_validate(r.json())

    # --- Filters ---

    def filter_options(self) -> FilterOptions:
        """Get available filter values (sources, countries, skills, etc.)."""
        r = self._get("filters/options")
        return FilterOptions.model_validate(r.json())


class AsyncJobsAPI:
    """Asynchronous JobsAPI client.

    Usage:
        async with AsyncJobsAPI(api_key="japi_...") as client:
            results = await client.search_signals(SignalFilters(skills=["Python"]))
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        max_retries: int = MAX_RETRIES,
    ):
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={"X-API-Key": api_key},
            timeout=timeout,
        )

    async def close(self):
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()

    async def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        import asyncio

        url = f"/api/v1/{path}"
        for attempt in range(self._max_retries):
            response = await self._client.request(method, url, **kwargs)
            if response.status_code == 429 and attempt < self._max_retries - 1:
                retry_after = int(response.headers.get("Retry-After", "2"))
                await asyncio.sleep(min(retry_after, 60))
                continue
            _raise_for_status(response)
            return response
        return response

    async def _get(self, path: str, **params) -> httpx.Response:
        return await self._request("GET", path, params=params)

    async def _post(self, path: str, json: dict | None = None) -> httpx.Response:
        return await self._request("POST", path, json=json)

    # --- Signals ---

    async def search_signals(
        self,
        filters: SignalFilters | dict,
        *,
        limit: int = 100,
        cursor: int | None = None,
        group_by_company: bool = False,
        signals_per_company: int = 5,
    ) -> SignalSearchResponse:
        """Search for job signals with filters."""
        body: dict = {
            "filters": _build_filters_dict(filters),
            "limit": limit,
            "group_by_company": group_by_company,
            "signals_per_company": signals_per_company,
        }
        if cursor is not None:
            body["cursor"] = cursor
        r = await self._post("signals/search", json=body)
        return SignalSearchResponse.model_validate(r.json())

    async def get_signal(self, signal_id: int) -> Signal:
        """Get a single signal by ID."""
        r = await self._get(f"signals/{signal_id}")
        return Signal.model_validate(r.json())

    async def batch_signals(self, ids: list[int]) -> list[Signal]:
        """Get multiple signals by IDs."""
        r = await self._post("signals/batch", json={"ids": ids})
        return [Signal.model_validate(s) for s in r.json()["signals"]]

    async def batch_search(self, queries: list[BatchSearchQuery | dict]) -> BatchSearchResponse:
        """Run multiple search queries, returning unique signals."""
        raw = []
        for q in queries:
            if isinstance(q, dict):
                raw.append(q)
            else:
                raw.append(q.model_dump(exclude_none=True))
        r = await self._post("signals/batch-search", json={"queries": raw})
        return BatchSearchResponse.model_validate(r.json())

    # --- Companies ---

    async def search_companies(
        self,
        filters: SignalFilters | dict,
        *,
        sort_by: str = "signal_count",
        sort_order: str = "desc",
        limit: int = 50,
        offset: int = 0,
        signals_per_company: int = 3,
    ) -> CompanySearchResponse:
        """Search companies by their job signals."""
        body: dict = {
            "filters": _build_filters_dict(filters),
            "sort_by": sort_by,
            "sort_order": sort_order,
            "limit": limit,
            "offset": offset,
            "signals_per_company": signals_per_company,
        }
        r = await self._post("companies/search", json=body)
        return CompanySearchResponse.model_validate(r.json())

    async def get_company(self, company_id: int) -> Company:
        """Get a single company by ID."""
        r = await self._get(f"companies/{company_id}")
        return Company.model_validate(r.json())

    async def batch_companies(self, ids: list[int]) -> list[Company]:
        """Get multiple companies by IDs."""
        r = await self._post("companies/batch", json={"ids": ids})
        return [Company.model_validate(c) for c in r.json()["companies"]]

    async def enrich_company(
        self,
        *,
        name: str | None = None,
        domain: str | None = None,
        linkedin_slug: str | None = None,
        company_link: str | None = None,
    ) -> CompanyEnrichResponse:
        """Enrich a company by identifier (name, domain, or LinkedIn)."""
        body = {}
        if name:
            body["name"] = name
        if domain:
            body["domain"] = domain
        if linkedin_slug:
            body["linkedin_slug"] = linkedin_slug
        if company_link:
            body["company_link"] = company_link
        r = await self._post("companies/enrich", json=body)
        return CompanyEnrichResponse.model_validate(r.json())

    # --- People ---

    async def search_people(
        self,
        company_id: int,
        filters: PeopleFilters | dict | None = None,
        *,
        limit: int = 5,
        exclude_person_ids: list[int] | None = None,
    ) -> PeopleSearchResponse:
        """Search people within a company (Professional plan)."""
        f = _build_filters_dict(filters) if filters else {"require_email": True}
        body: dict = {
            "company_id": company_id,
            "filters": f,
            "limit": limit,
        }
        if exclude_person_ids:
            body["exclude_person_ids"] = exclude_person_ids
        r = await self._post("people/search", json=body)
        return PeopleSearchResponse.model_validate(r.json())

    async def get_person(self, person_id: int) -> Person:
        """Get a single person by ID."""
        r = await self._get(f"people/{person_id}")
        return Person.model_validate(r.json())

    async def batch_people(self, ids: list[int]) -> list[Person]:
        """Get multiple people by IDs."""
        r = await self._post("people/batch", json={"ids": ids})
        return [Person.model_validate(p) for p in r.json()["people"]]

    # --- Semantic search ---

    async def search_semantic_titles(
        self,
        query: str,
        *,
        limit: int = 50,
        exclude_languages: list[str] | None = None,
        exclude_platforms: list[str] | None = None,
        exclude_domains: list[str] | None = None,
    ) -> SemanticTitleSearchResponse:
        """Search job titles semantically."""
        body: dict = {"query": query, "limit": limit}
        if exclude_languages:
            body["exclude_languages"] = exclude_languages
        if exclude_platforms:
            body["exclude_platforms"] = exclude_platforms
        if exclude_domains:
            body["exclude_domains"] = exclude_domains
        r = await self._post("semantic-titles/search", json=body)
        return SemanticTitleSearchResponse.model_validate(r.json())

    # --- Analytics ---

    async def aggregate_signals(
        self, filters: SignalFilters | dict | None = None
    ) -> AggregateResponse:
        """Aggregate signals by source and country."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        r = await self._post("signals/aggregate", json=body)
        return AggregateResponse.model_validate(r.json())

    async def timeseries(
        self,
        filters: SignalFilters | dict | None = None,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> TimeseriesResponse:
        """Get signal count timeseries."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        if start_date:
            body["start_date"] = start_date.isoformat()
        if end_date:
            body["end_date"] = end_date.isoformat()
        r = await self._post("signals/timeseries", json=body)
        return TimeseriesResponse.model_validate(r.json())

    async def timeseries_by_source_country(
        self,
        filters: SignalFilters | dict | None = None,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> TimeseriesBySourceCountryResponse:
        """Get signal count timeseries broken down by source and country."""
        body: dict = {}
        if filters:
            body["filters"] = _build_filters_dict(filters)
        if start_date:
            body["start_date"] = start_date.isoformat()
        if end_date:
            body["end_date"] = end_date.isoformat()
        r = await self._post("signals/timeseries_by_source_country", json=body)
        return TimeseriesBySourceCountryResponse.model_validate(r.json())

    async def filter_impact(self, filters: SignalFilters | dict) -> FilterImpactResponse:
        """Analyze the impact of each active filter on result count."""
        r = await self._post(
            "signals/filter-impact", json={"filters": _build_filters_dict(filters)}
        )
        return FilterImpactResponse.model_validate(r.json())

    # --- Filters ---

    async def filter_options(self) -> FilterOptions:
        """Get available filter values (sources, countries, skills, etc.)."""
        r = await self._get("filters/options")
        return FilterOptions.model_validate(r.json())
