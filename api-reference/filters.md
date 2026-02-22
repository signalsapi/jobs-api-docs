# Filters Reference

## Get Filter Options

`GET /api/v1/filters/options` — **Free+**

Returns all available values for dropdown/autocomplete fields. Cache this response — values change infrequently.

### Response

```json
{
  "sources": ["linkedin", "indeed", "glassdoor", "workday"],
  "signal_countries": ["US", "UK", "DE", "CA", "AU", ...],
  "company_countries": ["US", "UK", "DE", ...],
  "industries": ["Technology", "Financial Services", "Healthcare", ...],
  "skills": ["Python", "JavaScript", "Go", "Kubernetes", ...],
  "remote_types": ["Remote", "Hybrid", "On-site"],
  "seniority_levels": ["Intern", "Entry", "Mid", "Senior", "Lead", "Executive"]
}
```

### SDK

```python
options = client.filter_options()
print("Available skills:", options.skills[:10])
print("Countries:", options.signal_countries)
```

---

## Signal Filter Fields

These fields are used in `filters` for signal search, company search, analytics, and filter impact endpoints.

### Text Search

| Field | Type | Description |
|-------|------|-------------|
| `semantic_query` | string | Semantic job title search (expands to related titles via embeddings) |
| `search_terms` | string[] | Match title OR description (OR logic) |
| `title_search_terms` | string[] | Match title only |
| `description_search_terms` | string[] | Match description only |
| `stop_words` | string[] | Exclude if found in title OR description |
| `title_stop_words` | string[] | Exclude if found in title |
| `description_stop_words` | string[] | Exclude if found in description |
| `company_search_terms` | string[] | Match company name/description |
| `company_stop_words` | string[] | Exclude if found in company fields |

### Skills

| Field | Type | Description |
|-------|------|-------------|
| `skills` | string[] | Include signals with ALL of these skills (AND logic) |
| `exclude_skills` | string[] | Exclude signals with ANY of these skills (OR logic) |

### Salary

| Field | Type | Description |
|-------|------|-------------|
| `yearly_salary_min` | float | Minimum yearly salary in USD |
| `yearly_salary_max` | float | Maximum yearly salary in USD |

### Remote Type

| Field | Type | Description |
|-------|------|-------------|
| `remote_types` | string[] | Include: Remote, Hybrid, On-site (OR logic) |
| `exclude_remote_types` | string[] | Exclude remote types (OR logic) |

### Seniority

| Field | Type | Description |
|-------|------|-------------|
| `seniority_levels` | string[] | Include seniority levels (OR logic) |
| `exclude_seniority_levels` | string[] | Exclude seniority levels (OR logic) |

### Location

| Field | Type | Description |
|-------|------|-------------|
| `signal_countries` | string[] | Include signals from these countries |
| `exclude_signal_countries` | string[] | Exclude signals from these countries |
| `location_patterns` | string[] | Match location text patterns (2-100 chars each) |

### Source & Time

| Field | Type | Description |
|-------|------|-------------|
| `sources` | string[] | Filter by signal sources (linkedin, indeed, etc.) |
| `posted_after` | datetime | Only signals posted after this time |

### Flags

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enriched_only` | bool | true | Only signals with enriched company data |
| `healthy_only` | bool | true | Only signals from healthy companies |
| `has_apply_url` | bool | false | Only signals with apply URLs |
| `exclude_staffing` | bool | false | Exclude staffing agencies |

### Company Filters

Nested under `company_filters`:

| Field | Type | Description |
|-------|------|-------------|
| `industries` | string[] | Filter by company industries |
| `industries_mode` | string | `include` or `exclude` |
| `headcount_min` | int | Minimum employee count |
| `headcount_max` | int | Maximum employee count |
| `unknown_headcount` | bool | Include companies with unknown headcount |
| `company_countries` | string[] | Include companies from these countries |
| `exclude_company_countries` | string[] | Exclude companies from these countries |
| `open_jobs_min` | int | Min signals per company |
| `open_jobs_max` | int | Max signals per company |

### ID Filters

| Field | Type | Description |
|-------|------|-------------|
| `company_ids` | int[] | Only signals from these company IDs |
| `exclude_company_ids` | int[] | Exclude signals from these company IDs |
| `exclude_signal_ids` | int[] | Exclude these signal IDs |

### Role Datasets

| Field | Type | Description |
|-------|------|-------------|
| `role_dataset_ids` | string[] | Filter to signals matching these role datasets (UUIDs) |
| `role_dataset_min_score` | int | Min score for role dataset filter (0-100) |

---

## Example: Complex Filter

```python
from jobsapi import SignalFilters, CompanyFilters

filters = SignalFilters(
    skills=["Python", "FastAPI"],
    exclude_skills=["Java"],
    signal_countries=["US", "UK"],
    yearly_salary_min=120000,
    seniority_levels=["Senior", "Lead"],
    remote_types=["Remote", "Hybrid"],
    exclude_staffing=True,
    posted_after="2025-01-01T00:00:00Z",
    company_filters=CompanyFilters(
        headcount_min=50,
        headcount_max=5000,
        industries=["Technology", "Financial Services"],
    ),
)

results = client.search_signals(filters, limit=50)
```
