# Signals API

Job signals represent individual job postings discovered from multiple sources.

## Search Signals

`POST /api/v1/signals/search` — **Free+**

Search for job signals with comprehensive filtering.

### Request

```json
{
  "filters": {
    "skills": ["Python", "FastAPI"],
    "signal_countries": ["US", "UK"],
    "yearly_salary_min": 100000,
    "seniority_levels": ["Senior"],
    "enriched_only": true
  },
  "limit": 100,
  "cursor": null,
  "group_by_company": false,
  "signals_per_company": 5
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `filters` | object | required | See [Filters Reference](filters.md) |
| `limit` | int | 100 | Results per page (max varies by plan) |
| `cursor` | int | null | Pagination cursor from previous response |
| `group_by_company` | bool | false | Group results by company, return most recent signal per company |
| `signals_per_company` | int | 5 | Signals per company when grouping (1-20) |

### Response

```json
{
  "signals": [
    {
      "id": 12345,
      "title": "Senior Python Developer",
      "url": "https://example.com/job/12345",
      "company_id": 100,
      "company_name": "Acme Corp",
      "location": "San Francisco, CA",
      "country": "US",
      "posted_at": "2025-01-15T10:00:00Z",
      "source": "linkedin",
      "remote_type": "Hybrid",
      "yearly_salary_usd": 150000,
      "seniority_level": "Senior",
      "apply_url": "https://example.com/apply/12345",
      "relevance_score": 0.85,
      "title_similarity": 0.92,
      "company_signal_count": 15
    }
  ],
  "companies": {
    "100": {
      "id": 100,
      "name": "Acme Corp",
      "domain": "acme.com",
      "industry": "Technology",
      "headcount": 500,
      "country": "US"
    }
  },
  "next_cursor": 12345,
  "has_more": true,
  "total_count": 2500
}
```

### SDK

```python
from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key="japi_...")
results = client.search_signals(
    SignalFilters(
        skills=["Python"],
        signal_countries=["US"],
        yearly_salary_min=100000,
    ),
    limit=10,
)
```

---

## Get Signal

`GET /api/v1/signals/{id}` — **Free+**

Get a single signal by ID.

### Response

Returns a single signal object (same shape as in search results).

### SDK

```python
signal = client.get_signal(12345)
```

---

## Batch Get Signals

`POST /api/v1/signals/batch` — **Starter+**

Fetch multiple signals by ID in one request.

### Request

```json
{
  "ids": [1, 2, 3, 4, 5]
}
```

Max 1000 IDs. No duplicates allowed.

### Response

```json
{
  "signals": [...]
}
```

### SDK

```python
signals = client.batch_signals([1, 2, 3, 4, 5])
```

---

## Batch Search

`POST /api/v1/signals/batch-search` — **Starter+**

Run multiple search queries in one request. Returns unique signals matching at least one query.

### Request

```json
{
  "queries": [
    {
      "filters": {"skills": ["Python"], "signal_countries": ["US"]},
      "limit": 50
    },
    {
      "filters": {"skills": ["Go"], "signal_countries": ["US"]},
      "limit": 50
    }
  ]
}
```

Max 50 queries per request.

### Response

```json
{
  "signals": [...],
  "companies": {...},
  "total_count": 87
}
```

### SDK

```python
from jobsapi import BatchSearchQuery, SignalFilters

results = client.batch_search([
    BatchSearchQuery(filters=SignalFilters(skills=["Python"]), limit=50),
    BatchSearchQuery(filters=SignalFilters(skills=["Go"]), limit=50),
])
```

---

## Signal Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Unique signal ID |
| `url` | string | Original job posting URL |
| `title` | string | Job title |
| `company_id` | int | Associated company ID |
| `company_name` | string | Company name |
| `location` | string | Job location text |
| `country` | string | ISO country code |
| `posted_at` | datetime | When the job was posted |
| `source` | string | Source platform (linkedin, indeed, etc.) |
| `description` | string | Full job description |
| `remote_type` | string | Remote, Hybrid, On-site |
| `salary_raw` | string | Original salary text |
| `salary_min` | int | Parsed minimum salary |
| `salary_max` | int | Parsed maximum salary |
| `salary_currency` | string | Salary currency code |
| `salary_period` | string | yearly, monthly, hourly |
| `yearly_salary_usd` | float | Normalized yearly salary in USD |
| `seniority_level` | string | Entry, Mid, Senior, Lead, Executive |
| `apply_url` | string | Direct application URL |
| `relevance_score` | float | Relevance ranking score |
| `title_similarity` | float | Semantic similarity (when using semantic_query) |
| `company_signal_count` | int | Total signals for company (when group_by_company=true) |
