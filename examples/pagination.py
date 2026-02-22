"""Pagination — iterate through all results using cursor-based pagination."""

import os

from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

filters = SignalFilters(
    skills=["Kubernetes"],
    signal_countries=["US"],
    seniority_levels=["Senior"],
)

cursor = None
page = 0
total_fetched = 0

while True:
    results = client.search_signals(filters, limit=25, cursor=cursor)
    page += 1
    total_fetched += len(results.signals)

    print(
        f"Page {page}: {len(results.signals)} signals (total so far: {total_fetched}/{results.total_count})"
    )

    for signal in results.signals:
        print(f"  - {signal.title} at {signal.company_name}")

    if not results.has_more:
        break

    cursor = results.next_cursor
    print()

print(f"\nDone. Fetched {total_fetched} signals across {page} pages.")

client.close()
