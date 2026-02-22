# Analytics API

Aggregate and analyze signal data. **Starter plan and above.**

## Aggregate Signals

`POST /api/v1/signals/aggregate` — **Starter+**

Aggregate signal counts by source and country.

### Request

```json
{
  "filters": {
    "skills": ["Python"],
    "signal_countries": ["US", "UK", "DE"]
  }
}
```

Filters are optional. Without filters, aggregates all signals.

### Response

```json
{
  "data": [
    {"source": "linkedin", "country": "US", "count": 1200},
    {"source": "indeed", "country": "US", "count": 800},
    {"source": "linkedin", "country": "UK", "count": 400}
  ],
  "total": 2400
}
```

### SDK

```python
result = client.aggregate_signals(SignalFilters(skills=["Python"]))
for item in result.data:
    print(f"{item.source} / {item.country}: {item.count}")
```

---

## Timeseries

`POST /api/v1/signals/timeseries` — **Starter+**

Get daily signal counts over time.

### Request

```json
{
  "filters": {
    "skills": ["Python"]
  },
  "start_date": "2025-01-01",
  "end_date": "2025-01-31"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `filters` | object | Optional signal filters |
| `start_date` | date | Start of date range |
| `end_date` | date | End of date range |

### Response

```json
{
  "data": [
    {"date": "2025-01-01", "count": 150},
    {"date": "2025-01-02", "count": 180},
    {"date": "2025-01-03", "count": 120}
  ],
  "total": 450
}
```

### SDK

```python
from datetime import date

result = client.timeseries(
    SignalFilters(skills=["Python"]),
    start_date=date(2025, 1, 1),
    end_date=date(2025, 1, 31),
)
for point in result.data:
    print(f"{point.date}: {point.count}")
```

---

## Timeseries by Source & Country

`POST /api/v1/signals/timeseries_by_source_country` — **Starter+**

Multi-dimensional timeseries broken down by source and country.

### Request

Same as timeseries.

### Response

```json
{
  "data": [
    {"source": "linkedin", "country": "US", "date": "2025-01-01", "count": 80},
    {"source": "indeed", "country": "US", "date": "2025-01-01", "count": 40},
    {"source": "linkedin", "country": "UK", "date": "2025-01-01", "count": 30}
  ],
  "total": 150
}
```

### SDK

```python
result = client.timeseries_by_source_country(
    SignalFilters(skills=["Python"]),
    start_date=date(2025, 1, 1),
    end_date=date(2025, 1, 31),
)
```

---

## Filter Impact

`POST /api/v1/signals/filter-impact` — **Starter+**

Analyze how each active filter affects the result count. Useful for understanding which filters are most restrictive.

### Request

```json
{
  "filters": {
    "skills": ["Python"],
    "signal_countries": ["US"],
    "yearly_salary_min": 100000
  }
}
```

### Response

```json
{
  "current_count": 500,
  "impacts": [
    {
      "filter_name": "yearly_salary_min",
      "display_name": "Min Salary",
      "filter_value": "100000",
      "current_count": 500,
      "count_without_filter": 2000,
      "signals_gained": 1500,
      "breakdown": {
        "no_data_count": 800,
        "different_values": [
          ["50000-75000", 400],
          ["75000-100000", 300]
        ]
      }
    }
  ],
  "field_coverage": [
    {
      "field_name": "yearly_salary_usd",
      "display_name": "Salary",
      "total_with_data": 1200,
      "total_without_data": 800
    }
  ],
  "default_filter_insights": {
    "total_signals": 5000,
    "enriched_count": 4000,
    "healthy_count": 4500,
    "both_count": 3800
  }
}
```

### SDK

```python
impact = client.filter_impact(
    SignalFilters(skills=["Python"], yearly_salary_min=100000)
)
print(f"Current results: {impact.current_count}")
for item in impact.impacts:
    print(f"  {item.display_name}: removing gains +{item.signals_gained} signals")
```
