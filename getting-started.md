# Getting Started

## 1. Create an Account

Sign up at [api.jobsapi.com/register](https://api.jobsapi.com/register). You'll need:

- Email address
- Password (8+ characters)
- Name (optional)
- Company name (optional)

## 2. Verify Your Email

Check your inbox for a verification email and click the link. You must verify before you can log in.

## 3. Generate an API Key

1. Log in at [api.jobsapi.com/login](https://api.jobsapi.com/login)
2. Go to **Dashboard > API Keys**
3. Click **Create API Key**
4. Copy the key immediately — it won't be shown again

Your key looks like: `japi_a1b2c3d4e5f6...`

## 4. Make Your First Request

### With curl

```bash
curl -X POST https://api.jobsapi.com/api/v1/signals/search \
  -H "X-API-Key: japi_your_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {
      "skills": ["Python"],
      "signal_countries": ["US"]
    },
    "limit": 5
  }'
```

### With the Python SDK

```bash
pip install jobsapi
```

```python
import os
from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

results = client.search_signals(
    SignalFilters(skills=["Python"], signal_countries=["US"]),
    limit=5,
)

print(f"Found {results.total_count} signals")
for signal in results.signals:
    print(f"  {signal.title} - {signal.company_name} ({signal.location})")
```

## 5. Explore the API

- Browse [available filter options](api-reference/filters.md) to see what you can filter by
- Try [company search](api-reference/companies.md) to find hiring companies
- Use [semantic search](api-reference/semantic-search.md) to find related job titles
- Check the [examples](examples/) for more use cases

## Next Steps

- [Authentication](authentication.md) — how API keys work
- [Rate Limits](rate-limits.md) — understand your plan's limits
- [Pricing](pricing.md) — compare plans and features
