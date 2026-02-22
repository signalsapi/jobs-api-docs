# Authentication

All API requests require an API key passed in the `X-API-Key` header.

## Using Your API Key

```bash
curl -H "X-API-Key: japi_your_key_here" https://api.jobsapi.com/api/v1/filters/options
```

```python
from jobsapi import JobsAPI

client = JobsAPI(api_key="japi_your_key_here")
```

## Key Format

API keys are prefixed with `japi_` followed by 64 hex characters:

```
japi_a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2
```

Keys are hashed on the server — if you lose it, generate a new one.

## Key Scopes

| Scope | Access |
|-------|--------|
| `full` | All endpoints your plan allows |
| `read` | Read-only endpoints (GET requests) |

## Managing Keys

From your [dashboard](https://api.jobsapi.com/dashboard/keys):

- **Create** — generate a new key with a name and scope
- **Rename** — update the key's name for your reference
- **Revoke** — permanently disable a key

You can have multiple active keys (e.g., separate keys per environment).

## Error Responses

### 401 Unauthorized

Missing or invalid API key.

```json
{"detail": "Invalid API key"}
```

### 403 Forbidden

Valid key but insufficient plan tier or missing permission.

```json
{"detail": "Your plan (Free) does not include access to this endpoint. Upgrade to Starter or higher."}
```

### Key not working?

1. Verify the key is correct (no extra whitespace)
2. Check you're using the `X-API-Key` header (not `Authorization`)
3. Ensure your email is verified
4. Check if the key has been revoked in your dashboard
