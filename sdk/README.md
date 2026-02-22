# JobsAPI Python SDK

Official Python client for the [JobsAPI](https://api.jobsapi.com) job market data platform.

## Installation

```bash
pip install jobsapi
```

## Quick Start

```python
from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key="japi_your_key_here")

# Search for Python jobs in the US
results = client.search_signals(
    SignalFilters(skills=["Python"], signal_countries=["US"]),
    limit=10,
)

for signal in results.signals:
    print(f"{signal.title} at {signal.company_name}")
```

## Async Support

```python
from jobsapi import AsyncJobsAPI, SignalFilters

async with AsyncJobsAPI(api_key="japi_...") as client:
    results = await client.search_signals(
        SignalFilters(skills=["Python"]),
    )
```

## Features

- Sync and async clients
- Typed response models (Pydantic v2)
- Automatic retry on rate limits (429)
- All API endpoints covered: signals, companies, people, semantic search, analytics

## Documentation

See the [full documentation](../README.md) for API reference, guides, and examples.

## Development

```bash
pip install -e ".[dev]"
pytest
```
