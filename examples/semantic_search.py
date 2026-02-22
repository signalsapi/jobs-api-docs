"""Semantic title search — discover related job titles."""

import os

from jobsapi import JobsAPI

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

query = "machine learning engineer"
results = client.search_semantic_titles(query, limit=15)

print(f'Titles related to "{results.query}"')
print(f"Detected constraints: {results.constraints}\n")

for r in results.results:
    sim_bar = "#" * int(r.similarity * 20)
    print(f"  {r.similarity:.2f} {sim_bar:20s}  {r.title} ({r.signal_count} signals)")

client.close()
