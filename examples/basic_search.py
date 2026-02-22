"""Basic signal search — find Python jobs in the US."""

import os

from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

results = client.search_signals(
    SignalFilters(skills=["Python"], signal_countries=["US"]),
    limit=10,
)

print(f"Found {results.total_count} signals\n")

for signal in results.signals:
    company = results.companies.get(signal.company_id)
    salary = f"${signal.yearly_salary_usd:,.0f}/yr" if signal.yearly_salary_usd else "N/A"
    print(f"  {signal.title}")
    print(f"    Company:  {company.name if company else signal.company_name}")
    print(f"    Location: {signal.location or 'N/A'}")
    print(f"    Salary:   {salary}")
    print(f"    Source:   {signal.source}")
    print()

client.close()
