# Semantic Search API

AI-powered job title search. Find related job titles using embeddings and technology constraints.

## Search Semantic Titles

`POST /api/v1/semantic-titles/search` — **Free+**

Given a query like "python backend developer", finds semantically similar job titles ranked by relevance and signal volume.

### Request

```json
{
  "query": "python backend developer",
  "limit": 20,
  "exclude_languages": ["Java"],
  "exclude_platforms": [],
  "exclude_domains": []
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `query` | string | required | Job title query (1-255 chars) |
| `limit` | int | 50 | Max results (1-200) |
| `exclude_languages` | string[] | null | Exclude titles with these languages |
| `exclude_platforms` | string[] | null | Exclude titles with these platforms |
| `exclude_domains` | string[] | null | Exclude titles with these domains |

### Response

```json
{
  "results": [
    {
      "title": "Python Backend Developer",
      "similarity": 0.98,
      "signal_count": 450,
      "score": 441.0
    },
    {
      "title": "Senior Python Engineer",
      "similarity": 0.91,
      "signal_count": 320,
      "score": 291.2
    },
    {
      "title": "Backend Software Engineer - Python",
      "similarity": 0.87,
      "signal_count": 180,
      "score": 156.6
    }
  ],
  "query": "python backend developer",
  "constraints": {
    "language": "python",
    "platform": null,
    "domain": null
  },
  "total_filtered": 3
}
```

### How It Works

1. The query is parsed for technology constraints (language, platform, domain)
2. An embedding is generated for the query
3. Job titles are ranked by cosine similarity
4. Results are scored: `similarity * signal_count` — balancing relevance with market signal volume

### Use Cases

- **Discover related titles**: "data engineer" → Data Engineer, Analytics Engineer, Big Data Engineer, ETL Developer
- **Technology-specific search**: "react developer" → React Developer, Frontend React Engineer, React Native Developer
- **Scope exploration**: Understand what job titles exist for a given role

### SDK

```python
results = client.search_semantic_titles("python backend developer", limit=10)
for r in results.results:
    print(f"{r.title} (similarity: {r.similarity:.2f}, signals: {r.signal_count})")
```

---

## Result Fields

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Job title |
| `similarity` | float | Cosine similarity to query (0-1) |
| `signal_count` | int | Number of signals with this title |
| `score` | float | Combined relevance score |

## Constraints Fields

| Field | Type | Description |
|-------|------|-------------|
| `language` | string | Detected programming language constraint |
| `platform` | string | Detected platform constraint |
| `domain` | string | Detected domain/industry constraint |
