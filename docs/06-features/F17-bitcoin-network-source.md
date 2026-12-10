# F17 — Second source: Bitcoin network API

| | |
|---|---|
| **Status** | Done |
| **Owner** | Technical |
| **Files** | `pipeline/etl/network.py`, `pipeline/etl/http.py`, `pipeline/etl/db.py` (`save_blocks`), `db/init.sql`, `dashboard/app.py` |
| **Version** | v0.1 |

## Goal
Practise the Extract step with a real API, as the assignment asks: call the API, retry on errors and handle pagination. The data is about the same network as the model (Bitcoin), so nothing is mixed.

## Acceptance criteria
- [x] The pipeline calls the public mempool.space API, with retries and exponential backoff.
- [x] It reads several pages of blocks.
- [x] The raw answers are kept untouched in bronze.
- [x] Silver has one clean row per block, without duplicates or invalid blocks.
- [x] Running the pipeline twice does not duplicate blocks.
- [x] If the API is down, the run records the error and the Elliptic flow continues.
- [x] The dashboard shows the latest blocks.

## How it works
1. **Extract.** `fetch_pages` calls `GET /v1/blocks` and then `GET /v1/blocks/<height>` for the next pages (15 blocks each; `NETWORK_PAGES=3` gives 45 blocks). `RetryingHttpClient.get_json` retries after 2, 4, 8 and 16 seconds.
2. **Bronze.** Each answer is saved as `data/bronze/network/<run_id>/blocks_page=NNN.json`.
3. **Transform.** `transform_blocks` drops duplicate heights and blocks with missing fields, and keeps height, hash, time (UTC), number of transactions, size, weight and median fee.
4. **Load.** `save_blocks` inserts into `silver.btc_blocks` with `ON CONFLICT (height) DO NOTHING`.
5. **Dashboard.** The section "Bitcoin network activity" reads the table.

## How to use it
It runs inside the pipeline. Settings in `.env`: `NETWORK_API_URL` (default `https://mempool.space/api`) and `NETWORK_PAGES` (`0` turns the source off).

## Result
First run: 3 pages, 45 blocks received, 45 kept, 45 inserted. The API call needs no key and sends no personal data.

## Limits and risks
- The model is **not** applied to these blocks. It uses the 165 anonymous Elliptic variables, which cannot be rebuilt from raw transactions, and the API has no illicit/licit labels.
- Only block-level data is loaded, not individual transactions.
- An outage of the API leaves the table empty or out of date. The error is saved in `ops.pipeline_runs.stats`.
- A database created before this feature needs the new table: see the README.

## Tests
`pipeline/tests/test_network.py` (8 tests): pagination, stop at the first block, duplicates and invalid blocks, raw copy in bronze, retries that succeed, retries that give up, saving blocks and API outage without stopping the Elliptic flow.
