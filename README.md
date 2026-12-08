# Sales Feed Check

Did a store really sell nothing yesterday, or did its sales file fail to arrive? A demand planner looking at an empty spreadsheet can’t tell. This small command-line tool compares the daily counts reported by each store with the transactions that reached the planning system. It flags gaps before someone builds a forecast on them.

## Try it

Use Python 3.9 or later. No packages or accounts are required. From this folder, run:

```sh
python3 check_feed.py example-manifest.csv example-sales.csv
```

The fictional example prints:

```csv
store,date,expected,received,status
Downtown,2026-06-01,3,2,PARTIAL
Harbor,2026-06-01,0,0,OK
Midtown,2026-06-01,2,0,MISSING
```

Harbor explicitly reported zero. Midtown expected two records and received none. Downtown received only part of its file. A planner would check Downtown and Midtown before using either store’s totals.

## Use your own files

Export expected counts from the source system into a CSV with columns `store,date,expected_records`. Export received transactions into a second CSV with `store,date,sale_id`. Use YYYY-MM-DD dates and one unique sale ID per store and day. The example files show both formats. Pass the paths in the same order as above.

The report also flags unexpected store-days and extra transactions. Exit code 0 means the counts match, 1 means review the report, and 2 means an input was invalid (for example, a duplicate sale ID). The included example intentionally exits with 1.

## Limits

Matching counts don’t prove that the right transactions arrived or that their amounts are correct. The expected counts need to come from an independent, trustworthy source. A store-day missing from both inputs is invisible.

Run the checks with `python3 -m unittest -v`.
