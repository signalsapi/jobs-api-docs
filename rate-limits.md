# Rate Limits

JobsAPI enforces both per-minute rate limits and monthly request quotas.

## Limits by Plan

| Plan | Rate Limit | Monthly Quota | Max Results |
|------|-----------|---------------|-------------|
| Free | 10 req/min | 100 requests | 25 per request |
| Starter ($49/mo) | 60 req/min | 5,000 requests | 100 per request |
| Professional ($199/mo) | 300 req/min | 50,000 requests | 1,000 per request |

## Request Cost

Not all requests cost the same against your rate limit:

| Endpoint | Cost |
|----------|------|
| GET (single resource) | 0.5 |
| Search (signals, companies, semantic) | 1 |
| Analytics (aggregate, timeseries) | 2 |
| Enrich company | 2 |
| Batch operations | 3 |
| People search | 5 |

## Rate Limit Headers

Every API response includes rate limit headers:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 55
X-RateLimit-Reset: 1706745600
```

| Header | Description |
|--------|-------------|
| `X-RateLimit-Limit` | Your per-minute limit |
| `X-RateLimit-Remaining` | Requests remaining in current window |
| `X-RateLimit-Reset` | Unix timestamp when the window resets |

## Handling 429 Errors

When you exceed limits, the API returns `429 Too Many Requests`:

```json
{"detail": "Rate limit exceeded. Slow down."}
```

For monthly quota exceeded:

```json
{"detail": "Monthly request limit (100) exceeded. Upgrade your plan for higher limits."}
```

### Retry Strategy

The Python SDK retries on 429 automatically (up to 3 attempts). For manual handling:

```python
import time

def request_with_backoff(fn, *args, **kwargs):
    for attempt in range(3):
        try:
            return fn(*args, **kwargs)
        except RateLimitError as e:
            if e.retry_after:
                time.sleep(e.retry_after)
            else:
                time.sleep(2 ** attempt)
    raise
```

## Tips

- Use batch endpoints instead of many individual requests
- Cache `filter_options()` results (they change infrequently)
- Use `group_by_company=True` in signal search to reduce result volume
- Monitor your usage at [api.jobsapi.com/dashboard/billing](https://api.jobsapi.com/dashboard/billing)
