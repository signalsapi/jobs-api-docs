# Companies API

Companies are enriched with LinkedIn data, industry classification, headcount, and more.

## Search Companies

`POST /api/v1/companies/search` — **Free+**

Search companies by their job signals. Returns companies grouped with signal counts and previews.

### Request

```json
{
  "filters": {
    "skills": ["Python"],
    "signal_countries": ["US"]
  },
  "sort_by": "signal_count",
  "sort_order": "desc",
  "limit": 50,
  "offset": 0,
  "signals_per_company": 3
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `filters` | object | required | Same signal filters as signal search |
| `sort_by` | string | `signal_count` | `signal_count`, `latest_signal`, `name`, `headcount` |
| `sort_order` | string | `desc` | `asc` or `desc` |
| `limit` | int | 50 | Companies per page (max 200) |
| `offset` | int | 0 | Pagination offset |
| `signals_per_company` | int | 3 | Preview signals per company (0-10) |

### Response

```json
{
  "companies": [
    {
      "company": {
        "id": 100,
        "name": "Acme Corp",
        "domain": "acme.com",
        "industry": "Technology",
        "headcount": 500,
        "country": "US",
        "headquarters": "San Francisco, CA"
      },
      "signal_count": 15,
      "latest_signal_at": "2025-01-15T10:00:00Z",
      "signals": [
        {"id": 1, "title": "Senior Python Developer", "source": "linkedin", "posted_at": "2025-01-15T10:00:00Z", "location": "San Francisco"}
      ]
    }
  ],
  "total_company_count": 250,
  "offset": 0,
  "has_more": true
}
```

### SDK

```python
results = client.search_companies(
    SignalFilters(skills=["Python"]),
    sort_by="signal_count",
    limit=20,
)
for item in results.companies:
    print(f"{item.company.name}: {item.signal_count} jobs")
```

---

## Get Company

`GET /api/v1/companies/{id}` — **Free+**

Get a single company by ID.

### SDK

```python
company = client.get_company(100)
```

---

## Batch Get Companies

`POST /api/v1/companies/batch` — **Starter+**

Fetch multiple companies by ID.

### Request

```json
{
  "ids": [100, 200, 300]
}
```

### SDK

```python
companies = client.batch_companies([100, 200, 300])
```

---

## Enrich Company

`POST /api/v1/companies/enrich` — **Starter+**

Look up and enrich a company by name, domain, or LinkedIn. At least one identifier required.

### Request

```json
{
  "name": "Stripe",
  "domain": "stripe.com",
  "linkedin_slug": "stripe"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Company name |
| `domain` | string | Company website domain |
| `company_link` | string | Full company URL |
| `linkedin_slug` | string | LinkedIn company slug |

### Response

```json
{
  "company": {
    "id": 500,
    "name": "Stripe",
    "domain": "stripe.com",
    "industry": "Financial Services",
    "headcount": 8000,
    "country": "US"
  },
  "confidence": 95,
  "source": "linkedin"
}
```

### SDK

```python
result = client.enrich_company(name="Stripe", domain="stripe.com")
print(f"{result.company.name} - {result.confidence}% confidence")
```

---

## Company Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Unique company ID |
| `name` | string | Company name |
| `domain` | string | Website domain |
| `linkedin_slug` | string | LinkedIn URL slug |
| `linkedin_uid` | string | LinkedIn numeric ID |
| `headquarters` | string | HQ location |
| `location` | string | Primary location |
| `country` | string | Country code |
| `industry` | string | Primary industry |
| `specialties` | string[] | Company specialties |
| `headline` | string | Company tagline |
| `description` | string | Company description |
| `website` | string | Full website URL |
| `type` | string | Company type |
| `founded` | string | Year founded |
| `headcount` | int | Employee count |
| `is_job_board` | bool | Whether this is a job board |
