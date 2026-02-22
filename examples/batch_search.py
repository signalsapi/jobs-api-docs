"""Batch search — run multiple queries and get unique results (Starter plan)."""

import os

from jobsapi import BatchSearchQuery, JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

# Search for Python OR Go OR Rust jobs in the US
results = client.batch_search(
    [
        BatchSearchQuery(
            filters=SignalFilters(skills=["Python"], signal_countries=["US"]),
            limit=30,
        ),
        BatchSearchQuery(
            filters=SignalFilters(skills=["Go"], signal_countries=["US"]),
            limit=30,
        ),
        BatchSearchQuery(
            filters=SignalFilters(skills=["Rust"], signal_countries=["US"]),
            limit=30,
        ),
    ]
)

print(f"Found {results.total_count} unique signals across 3 queries\n")

# Group by company for a summary
by_company: dict[int, list] = {}
for signal in results.signals:
    cid = signal.company_id or 0
    by_company.setdefault(cid, []).append(signal)

# Show top companies
sorted_companies = sorted(by_company.items(), key=lambda x: len(x[1]), reverse=True)
for company_id, signals in sorted_companies[:10]:
    company = results.companies.get(company_id)
    name = company.name if company else "Unknown"
    print(f"  {name}: {len(signals)} matching jobs")
    for s in signals[:3]:
        print(f"    - {s.title}")
    print()

client.close()
