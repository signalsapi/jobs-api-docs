"""Company search — find companies hiring for Go developers, sorted by job count."""

import os

from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

results = client.search_companies(
    SignalFilters(skills=["Go"], signal_countries=["US"]),
    sort_by="signal_count",
    sort_order="desc",
    limit=10,
    signals_per_company=3,
)

print(f"Found {results.total_company_count} companies hiring Go developers\n")

for item in results.companies:
    c = item.company
    print(f"  {c.name} ({c.industry or 'N/A'})")
    print(f"    Headcount: {c.headcount or 'N/A'}")
    print(f"    Open jobs: {item.signal_count}")
    if item.signals:
        print("    Recent roles:")
        for s in item.signals:
            print(f"      - {s.title} ({s.source})")
    print()

client.close()
