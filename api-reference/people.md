# People API

Find decision-makers at companies. **Professional plan only.**

## Search People

`POST /api/v1/people/search` — **Professional**

Search for people within a specific company.

### Request

```json
{
  "company_id": 100,
  "filters": {
    "titles": ["CTO", "VP Engineering", "Head of Engineering"],
    "countries": ["US"],
    "country_filter_mode": "any",
    "require_email": true
  },
  "limit": 5,
  "exclude_person_ids": []
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `company_id` | int | required | Company to search within |
| `filters.titles` | string[] | null | Filter by job titles |
| `filters.countries` | string[] | null | Filter by countries |
| `filters.country_filter_mode` | string | `any` | `any`, `all`, `include`, `exclude` |
| `filters.require_email` | bool | true | Only return people with email addresses |
| `limit` | int | 5 | Max results (1-100) |
| `exclude_person_ids` | int[] | null | Person IDs to exclude |

### Response

```json
{
  "people": [
    {
      "id": 5000,
      "first_name": "Jane",
      "last_name": "Doe",
      "name": "Jane Doe",
      "title": "CTO",
      "headline": "CTO at Acme Corp",
      "linkedin_url": "https://linkedin.com/in/janedoe",
      "email": "jane@acme.com",
      "email_status": "verified",
      "company_id": 100
    }
  ],
  "has_more": false,
  "cached": true
}
```

### SDK

```python
from jobsapi import PeopleFilters

results = client.search_people(
    company_id=100,
    filters=PeopleFilters(titles=["CTO", "VP Engineering"]),
    limit=5,
)
for person in results.people:
    print(f"{person.name} - {person.title} ({person.email})")
```

---

## Get Person

`GET /api/v1/people/{id}` — **Professional**

Get a single person by ID.

### SDK

```python
person = client.get_person(5000)
```

---

## Batch Get People

`POST /api/v1/people/batch` — **Professional**

Fetch multiple people by ID.

### Request

```json
{
  "ids": [5000, 5001, 5002]
}
```

### SDK

```python
people = client.batch_people([5000, 5001, 5002])
```

---

## Person Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Unique person ID |
| `first_name` | string | First name |
| `last_name` | string | Last name |
| `name` | string | Full name |
| `title` | string | Job title |
| `headline` | string | LinkedIn headline |
| `linkedin_url` | string | LinkedIn profile URL |
| `email` | string | Email address |
| `email_status` | string | Email verification status |
| `company_id` | int | Associated company ID |
