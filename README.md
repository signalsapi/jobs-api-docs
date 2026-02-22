# JobsAPI

Real-time job market data API. Search job signals, discover hiring companies, find decision-makers, and analyze market trends.

## Quick Start

```bash
pip install jobsapi
```

```python
from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key="japi_your_key_here")

results = client.search_signals(
    SignalFilters(skills=["Python"], signal_countries=["US"]),
    limit=10,
)

for signal in results.signals:
    company = results.companies.get(signal.company_id)
    print(f"{signal.title} at {company.name if company else signal.company_name}")
```

## Documentation

| Guide | Description |
|-------|-------------|
| [Getting Started](getting-started.md) | Create account, get API key, first request |
| [Authentication](authentication.md) | API key usage, headers, error codes |
| [Rate Limits](rate-limits.md) | Per-minute limits, monthly quotas, retry strategy |
| [Pricing](pricing.md) | Free, Starter, Professional plan comparison |

## API Reference

| Endpoint | Description | Plan |
|----------|-------------|------|
| [Signals](api-reference/signals.md) | Search, get, and batch job signals | Free+ |
| [Companies](api-reference/companies.md) | Search and enrich companies | Free+ |
| [Semantic Search](api-reference/semantic-search.md) | AI-powered job title search | Free+ |
| [Filters](api-reference/filters.md) | Available filter values and filter reference | Free+ |
| [Analytics](api-reference/analytics.md) | Aggregation, timeseries, filter impact | Starter+ |
| [People](api-reference/people.md) | Find decision-makers at companies | Professional |

## SDK & Examples

| Resource | Description |
|----------|-------------|
| [Python SDK](sdk/) | Install and use the official Python client |
| [Examples](examples/) | Runnable example scripts for common use cases |

## Base URL

```
https://api.jobsapi.com
```

All API endpoints are prefixed with `/api/v1/`.
