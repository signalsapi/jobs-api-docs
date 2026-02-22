# API Reference

Base URL: `https://api.jobsapi.com/api/v1`

All requests require an `X-API-Key` header. All request/response bodies are JSON.

## Endpoints

| Section | Endpoints | Plan |
|---------|-----------|------|
| [Signals](signals.md) | Search, get, batch, batch-search | Free+ |
| [Companies](companies.md) | Search, get, batch, enrich | Free+ |
| [Semantic Search](semantic-search.md) | AI-powered job title search | Free+ |
| [Filters](filters.md) | Available filter values + filter field reference | Free+ |
| [Analytics](analytics.md) | Aggregate, timeseries, filter impact | Starter+ |
| [People](people.md) | Search, get, batch people at companies | Professional |

## Common Patterns

### Pagination

Signal search uses cursor-based pagination:

```python
cursor = None
while True:
    results = client.search_signals(filters, cursor=cursor)
    process(results.signals)
    if not results.has_more:
        break
    cursor = results.next_cursor
```

Company search uses offset-based pagination:

```python
offset = 0
while True:
    results = client.search_companies(filters, offset=offset)
    process(results.companies)
    if not results.has_more:
        break
    offset += len(results.companies)
```

### Error Responses

All errors return JSON with a `detail` field:

```json
{"detail": "Description of what went wrong"}
```

| Status | Meaning |
|--------|---------|
| 400 | Invalid request body |
| 401 | Invalid or missing API key |
| 403 | Plan tier insufficient or missing permission |
| 404 | Resource not found |
| 429 | Rate limit or monthly quota exceeded |
| 502 | Upstream service error |
