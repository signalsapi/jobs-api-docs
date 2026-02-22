# Pricing

## Plans

| Feature | Free | Starter ($49/mo) | Professional ($199/mo) |
|---------|------|-------------------|------------------------|
| **Monthly requests** | 100 | 5,000 | 50,000 |
| **Rate limit** | 10/min | 60/min | 300/min |
| **Max results per request** | 25 | 100 | 1,000 |
| **Signal search** | yes | yes | yes |
| **Company search** | yes | yes | yes |
| **Semantic title search** | yes | yes | yes |
| **Filter options** | yes | yes | yes |
| **Batch operations** | - | yes | yes |
| **Analytics** | - | yes | yes |
| **Company enrichment** | - | yes | yes |
| **People search** | - | - | yes |

## Endpoint Access by Plan

### Free

- `POST /signals/search` — search job signals
- `GET /signals/{id}` — get single signal
- `POST /companies/search` — search companies
- `GET /companies/{id}` — get single company
- `POST /semantic-titles/search` — semantic job title search
- `GET /filters/options` — available filter values

### Starter (adds)

- `POST /signals/batch` — batch fetch signals by IDs
- `POST /signals/batch-search` — multi-query search
- `POST /signals/aggregate` — signal aggregation
- `POST /signals/timeseries` — signal timeseries
- `POST /signals/timeseries_by_source_country` — multi-dimensional timeseries
- `POST /signals/filter-impact` — filter impact analysis
- `POST /companies/batch` — batch fetch companies
- `POST /companies/enrich` — company enrichment

### Professional (adds)

- `POST /people/search` — search people at companies
- `GET /people/{id}` — get single person
- `POST /people/batch` — batch fetch people

## Upgrading

Manage your subscription at [api.jobsapi.com/dashboard/billing](https://api.jobsapi.com/dashboard/billing).

Plan changes take effect immediately. You're billed monthly via Stripe.
