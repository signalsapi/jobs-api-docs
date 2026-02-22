"""JobsAPI response and filter models."""

from datetime import date, datetime

from pydantic import BaseModel, Field

# --- Filter models (for building requests) ---


class CompanyFilters(BaseModel):
    """Company-level filters applied to signal search."""

    industries: list[str] | None = None
    industries_mode: str = "include"
    headcount_min: int | None = None
    headcount_max: int | None = None
    unknown_headcount: bool | None = None
    company_countries: list[str] | None = None
    exclude_company_countries: list[str] | None = None
    open_jobs_min: int | None = None
    open_jobs_max: int | None = None


class SignalFilters(BaseModel):
    """Filters for signal search endpoints."""

    # Semantic search
    semantic_query: str | None = None
    # Text search
    search_terms: list[str] | None = None
    title_search_terms: list[str] | None = None
    description_search_terms: list[str] | None = None
    # Stop words
    stop_words: list[str] | None = None
    title_stop_words: list[str] | None = None
    description_stop_words: list[str] | None = None
    # Company text search
    company_search_terms: list[str] | None = None
    company_stop_words: list[str] | None = None
    # Skills
    skills: list[str] | None = None
    exclude_skills: list[str] | None = None
    # Salary
    yearly_salary_min: float | None = None
    yearly_salary_max: float | None = None
    # Remote type
    remote_types: list[str] | None = None
    exclude_remote_types: list[str] | None = None
    # Seniority
    seniority_levels: list[str] | None = None
    exclude_seniority_levels: list[str] | None = None
    # Location
    signal_countries: list[str] | None = None
    exclude_signal_countries: list[str] | None = None
    location_patterns: list[str] | None = None
    # Source
    sources: list[str] | None = None
    # Time
    posted_after: datetime | None = None
    # Flags
    enriched_only: bool = True
    healthy_only: bool = True
    has_apply_url: bool = False
    exclude_staffing: bool = False
    # Company filters
    company_filters: CompanyFilters | None = None
    # ID filters
    company_ids: list[int] | None = None
    exclude_company_ids: list[int] | None = None
    exclude_signal_ids: list[int] | None = None
    # Role datasets
    role_dataset_ids: list[str] | None = None
    role_dataset_min_score: int | None = None


class PeopleFilters(BaseModel):
    """Filters for people search."""

    titles: list[str] | None = None
    countries: list[str] | None = None
    country_filter_mode: str = "any"
    require_email: bool = True


# --- Response models ---


class Company(BaseModel):
    """Company data."""

    id: int
    name: str | None = None
    domain: str | None = None
    linkedin_slug: str | None = None
    linkedin_uid: str | None = None
    headquarters: str | None = None
    location: str | None = None
    country: str | None = None
    industry: str | None = None
    specialties: list[str] | None = None
    headline: str | None = None
    description: str | None = None
    website: str | None = None
    type: str | None = None
    founded: str | None = None
    headcount: int | None = None
    is_job_board: bool | None = None


class Signal(BaseModel):
    """Job signal data."""

    id: int
    url: str | None = None
    title: str | None = None
    company_id: int | None = None
    company_name: str | None = None
    location: str | None = None
    country: str | None = None
    posted_at: datetime | None = None
    source: str | None = None
    description: str | None = None
    remote_type: str | None = None
    salary_raw: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    salary_currency: str | None = None
    salary_period: str | None = None
    yearly_salary_usd: float | None = None
    seniority_level: str | None = None
    apply_url: str | None = None
    relevance_score: float | None = None
    title_similarity: float | None = None
    company_signal_count: int | None = None


class SignalPreview(BaseModel):
    """Slim signal preview in company search results."""

    id: int
    title: str | None = None
    source: str | None = None
    posted_at: datetime | None = None
    location: str | None = None


class SignalSearchResponse(BaseModel):
    """Response from signal search."""

    signals: list[Signal]
    companies: dict[int, Company]
    next_cursor: int | None = None
    has_more: bool
    total_count: int


class CompanyWithSignals(BaseModel):
    """Company with signal count and previews."""

    company: Company
    signal_count: int
    latest_signal_at: datetime | None = None
    signals: list[SignalPreview]


class CompanySearchResponse(BaseModel):
    """Response from company search."""

    companies: list[CompanyWithSignals]
    total_company_count: int
    offset: int
    has_more: bool


class CompanyEnrichResponse(BaseModel):
    """Response from company enrichment."""

    company: Company
    confidence: int = Field(ge=0, le=100)
    source: str


class Person(BaseModel):
    """Person data."""

    id: int
    first_name: str | None = None
    last_name: str | None = None
    name: str | None = None
    title: str | None = None
    headline: str | None = None
    linkedin_url: str | None = None
    email: str | None = None
    email_status: str | None = None
    company_id: int


class PeopleSearchResponse(BaseModel):
    """Response from people search."""

    people: list[Person]
    has_more: bool
    cached: bool


class SemanticTitleResult(BaseModel):
    """Single semantic title search result."""

    title: str
    similarity: float
    signal_count: int
    score: float


class SemanticConstraints(BaseModel):
    """Parsed query constraints from semantic search."""

    language: str | None = None
    platform: str | None = None
    domain: str | None = None


class SemanticTitleSearchResponse(BaseModel):
    """Response from semantic title search."""

    results: list[SemanticTitleResult]
    query: str
    constraints: SemanticConstraints
    total_filtered: int


class AggregateItem(BaseModel):
    """Single aggregation result."""

    source: str | None = None
    country: str | None = None
    count: int


class AggregateResponse(BaseModel):
    """Response from signal aggregation."""

    data: list[AggregateItem]
    total: int


class TimeseriesItem(BaseModel):
    """Single timeseries data point."""

    date: date
    count: int


class TimeseriesResponse(BaseModel):
    """Response from signal timeseries."""

    data: list[TimeseriesItem]
    total: int


class TimeseriesBySourceCountryItem(BaseModel):
    """Multi-dimensional timeseries data point."""

    source: str | None = None
    country: str | None = None
    date: date
    count: int


class TimeseriesBySourceCountryResponse(BaseModel):
    """Response from multi-dimensional timeseries."""

    data: list[TimeseriesBySourceCountryItem]
    total: int


class FilterOptions(BaseModel):
    """Available filter options."""

    sources: list[str]
    signal_countries: list[str]
    company_countries: list[str]
    industries: list[str]
    skills: list[str]
    remote_types: list[str]
    seniority_levels: list[str]


class FilterBreakdown(BaseModel):
    """Breakdown of why signals are excluded."""

    no_data_count: int
    different_values: list[tuple[str, int]]


class FilterImpactItem(BaseModel):
    """Single filter impact result."""

    filter_name: str
    display_name: str
    filter_value: str
    current_count: int
    count_without_filter: int
    signals_gained: int
    breakdown: FilterBreakdown | None = None


class DefaultFilterInsights(BaseModel):
    """Insights on how default filters affect signal counts."""

    total_signals: int
    enriched_count: int
    healthy_count: int
    both_count: int


class FieldCoverageItem(BaseModel):
    """Coverage statistics for a single field."""

    field_name: str
    display_name: str
    total_with_data: int
    total_without_data: int


class FilterImpactResponse(BaseModel):
    """Response from filter impact analysis."""

    current_count: int
    impacts: list[FilterImpactItem]
    field_coverage: list[FieldCoverageItem]
    default_filter_insights: DefaultFilterInsights


class BatchSearchQuery(BaseModel):
    """A single query in a batch search request."""

    filters: SignalFilters
    limit: int = 100


class BatchSearchResponse(BaseModel):
    """Response from batch search."""

    signals: list[Signal]
    companies: dict[int, Company]
    total_count: int
