# ReData

[![Regression tests](https://github.com/theraghavraman/redata/actions/workflows/full-regression-tests.yml/badge.svg)](https://github.com/theraghavraman/redata/actions/workflows/full-regression-tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23314956.svg)](https://doi.org/10.5281/zenodo.23314956)

ReData copies tables, files and API data into DuckDB and keeps those copies up to date. It saves where each sync stopped, so the next run only reads what's new. When a source adds a column or changes a type, it deals with that instead of failing. There's a browser page on top for looking at, cleaning, querying and charting the data.

## Quick start

Python 3.9+.

```bash
git clone https://github.com/theraghavraman/redata.git
python -m pip install ./redata

redata connection add --type sqlite --name shop --set path=/path/to/shop.db
redata stream add --connection shop --source orders --mode upsert --cursor updated_at --keys order_id --target orders
redata sync orders
redata sql "SELECT count(*) FROM staging.orders"
```

Run `redata sync orders` again and it only picks up what changed:

```text
success  staging.orders  read 4  written 4  rows now 5  cursor 2026-01-01 11:00:00 -> 2026-01-02 09:00:00  2 new, 2 updated or re-checked.
```

Drivers for other databases are extras: `./redata[postgres]`, `[mysql]`, `[sqlserver]`, `[snowflake]`, `[s3]` or `[all]`.

Other useful commands:

- `redata sync --all` runs everything and exits 1 if anything fails (handy for cron).
- `redata runs` shows history.
- `redata stream list` shows the saved cursors.
- `redata serve` starts the browser page and the scheduler.

## Sources

Postgres (including Neon, Supabase and RDS), MySQL/MariaDB, SQL Server and Azure SQL, Snowflake, SQLite, a local folder of CSV/JSON/Parquet/Excel files, S3 or anything S3-compatible (R2, MinIO), a file at a URL, and JSON REST APIs with paging and a `since` parameter.

For Snowflake, ReData can generate a key pair for you and show the `ALTER USER` statement to run. Keys are the default because Snowflake is phasing out password-only logins during 2026. Browser SSO and tokens work too.

## Sync modes

| Mode | Reads | Writes | Use it when | Misses |
| --- | --- | --- | --- | --- |
| `full` | everything | builds a new table, then swaps it in | the table is small or has no usable cursor | nothing, but no history either |
| `append` | rows past the cursor | inserts | rows are only ever added | edits and deletes |
| `upsert` | rows at or past the cursor | replaces those keys in one transaction | rows get edited and `updated_at` moves | deletes, and edits that don't move the cursor |

Upsert re-reads the last cursor value on purpose. Several rows can share it, and one might be written after the last sync passed by. The key stops that from creating duplicates.

For folders and S3, the "cursor" is the file list: only new or changed files are loaded.

The cursor is saved only after the rows are in. A failed run leaves the cursor and the table as they were. One caveat: if the process dies between inserting and saving, `append` can load the same rows twice. Use `upsert` if that matters.

## Schema changes

| At the source | In staging |
| --- | --- |
| new column | added; older rows get NULL |
| column removed | kept; newer rows get NULL |
| integers start having decimals | column becomes `DOUBLE` |
| dates start having times | column becomes `TIMESTAMP` |
| text shows up in a number column | column becomes `VARCHAR` |
| `007` going into an integer column | column becomes `VARCHAR` (so the leading zeros survive) |

DuckDB quietly rounds 2.75 to 3 when you insert it into a `BIGINT`. So before each insert, ReData casts the incoming values to the column type and back. If anything changes, it widens the column first. Columns only ever get wider. Nothing is dropped or renamed automatically.

## Scheduling

Under `redata serve`, syncs can run every 5 minutes up to once a day. One worker runs them one at a time, so two syncs never write together. Every run is logged in `redata_ops.sync_runs`, which you can query like any other table. Without the server, put `redata sync --all` in cron or Task Scheduler.

## When to use something else

ReData is a single-machine tool: one process, one DuckDB file, the sources listed above. Other tools are a better fit in these cases.

| If you need | Use | Why |
| --- | --- | --- |
| Many SaaS sources (Salesforce, HubSpot, Stripe, ad platforms) | [Airbyte](https://airbyte.com) or [dlt](https://dlthub.com) | Both ship far more connectors than ReData's nine |
| A pipeline library inside your own Python code, loading to a warehouse | [dlt](https://dlthub.com) | It is built to be imported and orchestrated; ReData is a command and a server |
| A managed or team-shared ingestion service, with a UI, retries and alerting | [Airbyte](https://airbyte.com) | It runs as a service for many users; ReData runs on one laptop |
| Loads into Snowflake, BigQuery or Postgres as the destination | dlt or Airbyte | ReData only writes to DuckDB |
| Change data capture from a database log, including deletes | [Debezium](https://debezium.io) or Airbyte's CDC sources | ReData reads by cursor, so it does not see deletes |

ReData fits when the destination is a local DuckDB file, the sources are a few databases, files or APIs, and you want the sync state, schema-drift rules and run log in one place you can read.

## Speed

On an M2 laptop (8 GB, DuckDB on 2 threads), syncing from a local SQLite file:

| Rows | Full load | Append 10% | Upsert 10% new + 5% changed |
| ---: | ---: | ---: | ---: |
| 1M | 1.6 s | 0.2 s | 0.4 s |
| 10M | 16.6 s | 1.8 s | 4.4 s |

The source was local, so there's no network time in these. The raw numbers and how they were measured are in [benchmarks/RESULTS.md](benchmarks/RESULTS.md).

## The browser page

You can open `index.html` (or the GitHub Pages site) on its own for files up to about 1M rows. For bigger files, run `./start-engine.sh` (or `start-engine.bat` on Windows). That starts the local engine and opens the page at `http://127.0.0.1:8765`. The data lives in DuckDB, and the page only fetches what it shows. A 10M-row, 1 GB CSV imports and profiles in about 13 s on a 4-core CI runner.

The page has an explorer, column profiling, cleaning, a SQL lab, charts, descriptive stats, a t-test, correlation and regression, group-by, a formula builder and a Markdown report export. The included dataset is fake.

The engine only listens on `127.0.0.1`. It checks the `Host` header and wants a per-run token on every request, so other sites can't read your data through it. Saved passwords sit in `engine/workspace/secrets.json`, apart from the rest of the settings, and are never sent back to the page. See [SECURITY.md](SECURITY.md).

## Code and tests

The engine is in [`engine/redata`](engine/redata). `connectors.py` has the sources, `pipeline.py` has the sync logic, the scheduler and the run log, and `server.py` is the FastAPI app.

```bash
python -m pip install "./redata[test]"
python -m pytest redata/tests
```

The tests run real syncs from SQLite and folders into DuckDB, with no network needed.

## Citing

The DOI [10.5281/zenodo.23314956](https://doi.org/10.5281/zenodo.23314956) points to v0.1.0. That release came before the `redata` command line existed. Metadata is in [CITATION.cff](CITATION.cff).

## License

The code is MIT. The docs in `docs/` are CC BY 4.0. Third-party licenses are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
