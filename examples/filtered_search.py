"""Advanced filtered search — senior remote Python roles with salary requirements."""

import os

from jobsapi import CompanyFilters, JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

filters = SignalFilters(
    skills=["Python", "FastAPI"],
    exclude_skills=["Java"],
    signal_countries=["US", "UK"],
    yearly_salary_min=120000,
    seniority_levels=["Senior", "Lead"],
    remote_types=["Remote"],
    exclude_staffing=True,
    company_filters=CompanyFilters(
        headcount_min=50,
        headcount_max=5000,
        industries=["Technology"],
    ),
)

results = client.search_signals(filters, limit=20)

print(f"Found {results.total_count} matching signals\n")

for signal in results.signals:
    company = results.companies.get(signal.company_id)
    print(f"  {signal.title}")
    print(
        f"    Company:   {company.name if company else 'N/A'} ({company.headcount or '?'} employees)"
    )
    print(
        f"    Salary:    ${signal.yearly_salary_usd:,.0f}/yr"
        if signal.yearly_salary_usd
        else "    Salary:    N/A"
    )
    print(f"    Seniority: {signal.seniority_level or 'N/A'}")
    print(f"    Remote:    {signal.remote_type or 'N/A'}")
    print()

client.close()
