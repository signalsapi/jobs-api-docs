"""Analytics — timeseries and aggregation analysis (Starter plan)."""

import os
from datetime import date, timedelta

from jobsapi import JobsAPI, SignalFilters

client = JobsAPI(api_key=os.environ["JOBSAPI_KEY"])

filters = SignalFilters(skills=["Python"], signal_countries=["US"])

# Aggregate by source and country
agg = client.aggregate_signals(filters)
print(f"Signal distribution ({agg.total} total):\n")
for item in agg.data[:10]:
    print(f"  {item.source:15s} | {item.country or 'N/A':5s} | {item.count:,}")

# Timeseries for the last 30 days
end = date.today()
start = end - timedelta(days=30)

ts = client.timeseries(filters, start_date=start, end_date=end)
print(f"\nDaily signal counts (last 30 days, {ts.total} total):\n")
for point in ts.data:
    bar = "#" * (point.count // 10)
    print(f"  {point.date}  {point.count:5d}  {bar}")

client.close()
