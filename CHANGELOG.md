# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.2] - 2026-11-28

### Added

- **Documentation for insider `valueFlag`**: insider rows from `fb.insider_transactions.ticker()` and `fb.screener.insider_trading()` (sync and async) carry the v2 API's `valueFlag`: `null` on normal rows, `price_implausible` when the filer typed the total proceeds into the price field (about 300 rows in the whole archive), so that row's `pricePerShare` and `totalValue` must not be summed. The field already passed through both the raw-dict and DataFrame branches with no SDK code change; docstrings, a README section (with a filtering example and the open-market `Purchase`/`Sale` note) and unit tests now cover it. `totalValue` is shares × price on every other row since the API's November 2026 value repair
- **Senate pause noted** in the README: Senate rows stop at 2026-10-22 while collection is paused; House continues

### Changed

- **DataFrame shape**: insider frames gain a `valueFlag` column (it arrives from the API, not from this release). Code that asserts an exact column set needs updating

### Fixed

- **CI on Python 3.9**: GitHub's `ubuntu-latest` runner moved to Ubuntu 26.04, which has no Python 3.9, so the 3.9 job failed at setup. It now runs on `ubuntu-24.04` (CI and release workflows); the package still supports 3.9

## [0.3.1] - 2026-09-07

### Added

- **`cik` on app ratings**: the v2 API now carries the company's SEC Central Index Key on the app-ratings response, and both DataFrame branches expose it as a `cik` column (`per_app=True` and the blended view). It is one value per company, repeated down the frame, kept as a string because the leading zeros are part of the identifier, and `None` for an issuer with no SEC registration such as a non-US listing. The raw-dict branch carried it already, being a passthrough. A CIK survives what a symbol does not: renames (BK became BNY) and recycled symbols, so it is the key to join app ratings to the insider, lobbying, contracts and patents datasets

## [0.3.0] - 2026-09-04

### Added

- **Per-app app ratings**: `fb.app_ratings.ticker(..., as_dataframe=True, per_app=True)` (sync and async) returns the granular frame the v2 API's new `apps[]` carries — one row per app per observation with `platform`, `app_id`, `app_name`, `score`, `ratings_count` and `install_count`. A company can publish many apps (Apple has 140 on iOS), and the blended per-date view necessarily reports only its biggest on each store; the per-app frame does no blending and derives no company score, leaving the weighting to the caller. Deliberately **not** indexed by `date`, since a date carries one row per app
- **`app_id` on the app-ratings chart**: `fb.plot.app_ratings(..., app_id=...)` charts one specific app rather than the company's largest on that store, and raises listing the available ids when the requested one is absent
- **Documentation**: README "App ratings: the per-app view (`per_app=True`)" section covering the columns, the unindexed frame, the null `app_id` case and the plotting parameter
- **Congressional amount metadata on the screener**: `fb.screener.congress_house()` and `fb.screener.congress_senate()` rows (sync and async) now carry `amountRaw` and `amountFlag`, matching the ticker-level endpoints since 0.2.8. On rows whose `amount` was normalized to its STOCK Act bracket, `amountRaw` preserves the string as originally filed; `amountFlag` is `review` or `ambiguous` when the filed amount could not be safely normalized; both are `null` on clean rows. The fields are emitted by the v2 API and pass through both the raw-dict and DataFrame branches with no SDK code changes; docstrings, README, unit tests and integration tests now cover them

### Changed

- **DataFrame shape**: the congress screener frames gain `amountRaw` and `amountFlag` columns. Code that asserts an exact column set (`set(df.columns) == {...}`) or compares frames for equality needs updating

### Fixed

- **App-ratings chart with a mismatched store**: passing an iOS `app_id` with `store="play"` (or the reverse) relabelled that app's series as the other platform's and plotted it. It now raises, naming the store the app actually lives on

### Notes

- Also carries the congressional screener changes written up as 0.2.10 on 2026-08-26, which were never tagged or published: PyPI goes from 0.2.9 straight to this release
- Purely additive: `per_app=False` remains the default and the blended frame is byte-for-byte unchanged. An API deployment predating `apps[]` yields an empty per-app frame rather than an error, so the SDK can ship before or after the API
- The raw-dict branch is purely additive — no call-site changes are required to receive the new fields

## [0.2.9] - 2026-08-14

### Added

- **`cik` field on four datasets**: rows from `fb.insider_transactions.ticker()`, `fb.government_contracts.ticker()`, `fb.corporate_lobbying.ticker()`, and `fb.patent_filings.ticker()` (and their async equivalents) now carry `cik` — the SEC Central Index Key of the company as of that record, as a 10-digit zero-padded **string** (`"0000320193"`); `null` where the record has no entity resolution. The field is emitted by the v2 API and passes through both the raw-dict and DataFrame branches with no SDK code changes; tests pin the passthrough (including that the DataFrame column stays string-typed — leading zeros are data)
- **Documentation**: README "Company identifier (`cik`)" section covering the field, its string typing, the null case, and its use for joining to SEC-keyed datasets

### Changed

- **DataFrame shape**: `as_dataframe=True` frames for the four datasets above gain a `cik` column. Code that asserts an exact column set needs updating

## [0.2.8] - 2026-07-28

### Added

- **Congressional account owner**: House and Senate trade rows now carry `owner` — the beneficial owner of the traded account: `SELF`, `SP` (spouse), `DC` (dependent child), `JT` (joint), or an account code. Senate filings that leave the owner column blank report `UNKNOWN`; House filings that leave it blank report `SELF`, per the House PTR-form instructions. Available on `fb.house_trades.ticker()`, `fb.senate_trades.ticker()`, their async equivalents, and the `fb.screener.congress_house()` / `fb.screener.congress_senate()` rows
- **Congressional amount normalization metadata**: ticker-level trade rows also carry `amountRaw` and `amountFlag`. `amount` is now normalized to the ten statutory STOCK Act brackets whenever the filed string is an unambiguous formatting variant of one (open-ended categories like `Over $1,000,000` are kept as filed); on normalized rows `amountRaw` preserves the string as originally filed. When the filed amount could not be safely normalized, `amount` keeps the raw filed string (or `Unknown` when the filing had no usable amount) and `amountFlag` is `review` or `ambiguous`; on all other rows both fields are `null`
- **Documentation**: README "Congressional trade fields" section covering the new fields, and expanded docstrings on the sync/async ticker and screener methods
- **Tests**: Unit tests assert the new fields pass through in both the raw-dict and DataFrame branches, including the null cases; integration tests assert the keys are present on live responses

### Changed

- **DataFrame shape**: `fb.house_trades.ticker(..., as_dataframe=True)` and `fb.senate_trades.ticker(..., as_dataframe=True)` gain `owner`, `amountRaw` and `amountFlag` columns; the congress screener frames gain an `owner` column. Code that asserts an exact column set (`set(df.columns) == {...}`) or compares frames for equality needs updating

### Notes

- `owner` and `disclosureDate` are nullable, but nulls are rare in practice: the pipeline's key-hygiene reconcile upload backfilled both fields onto historical rows in place. Code should still handle missing values with `pandas.isna()` — the `.dropna()` caveat from 0.2.6 applies to any row a reconcile could not fill
- The raw-dict branch is purely additive — no call-site changes are required to receive the new fields

## [0.2.7] - 2026-07-24

### Changed

- **Tooling**: pinned the ruff rule set to `E4`/`E7`/`E9`/`F` in `[tool.ruff.lint]`. `ruff check .` previously ran with no ruff configuration, so it followed whatever ruff's current defaults were; 0.16.0 widened that selection and turned CI red with 455 findings in unchanged code. These four groups are ruff's long-standing defaults, so enforcement is unchanged — it just no longer moves when ruff releases
- **Tooling**: mypy no longer follows numpy's stubs. numpy ships inline stubs using PEP 695 `type` statements, which mypy only parses when both its target `python_version` and the interpreter it runs under are 3.12+, so a numpy release aborted the entire run on the lower matrix jobs. Raising `python_version` alone does not fix this — it clears the target check but not the interpreter one. `python_version` stays at `3.10`, so the 3.9 target is still exercised, and no public API surfaces numpy types

## [0.2.6] - 2026-07-24

### Added

- **Congressional disclosure date**: House and Senate trade rows now carry `disclosureDate` alongside the transaction `date` — the date the trade was publicly disclosed in the member's periodic transaction report. The gap between the two is the reporting lag. Available on `fb.house_trades.ticker()`, `fb.senate_trades.ticker()`, their async equivalents, and the `fb.screener.congress_house()` / `fb.screener.congress_senate()` rows
- **Congressional trade date documentation**: README section explaining the two dates, and expanded docstrings on the sync/async ticker and screener methods
- **Tests**: Unit tests assert `disclosureDate` passes through in both the raw-dict and DataFrame branches, including the null case for historical rows; integration tests assert the key is present on live responses

### Changed

- **DataFrame shape**: `fb.house_trades.ticker(..., as_dataframe=True)`, `fb.senate_trades.ticker(..., as_dataframe=True)` and the congress screener frames gain a `disclosureDate` column. Code that asserts an exact column set (`set(df.columns) == {...}`) or compares frames for equality needs updating

### Notes

- `disclosureDate` is `null` for rows collected before the upstream pipeline captured the field. In a DataFrame the missing value reads as `None` or `NaN` depending on the pandas version, so test it with `pandas.isna()` rather than `is None`
- **`.dropna()` caveat**: because historical rows have no disclosure date, calling `.dropna()` on a congressional trades DataFrame now drops those rows entirely. Use `.dropna(subset=[...])` if that is not what you want
- `date_from` / `date_to` bound the transaction date, not the disclosure date
- The raw-dict branch is purely additive — no call-site changes are required there to receive the new field

## [0.2.5] - 2026-06-18

### Added

- **Patent Filings Endpoint**: `fb.patent_filings.ticker("AAPL")` — fetch USPTO granted patents mapped to a ticker, with grant date, title, type, claim counts, citations, assignee, inventors, and CPC classifications (`/patent-filings/{SYMBOL}`)
- **Patent Filings Screener**: `fb.screener.patent_filings()` — cross-ticker patent filings with summary stats (total patents, tickers, top CPC sections) (`/screener/patent-filings`)
- **Patent Filings Plotting**: `fb.plot.patent_filings()` — visualize patent grants as bars sized by claim count on a secondary y-axis overlaid on a price chart, with hover details showing title, type, and CPC section
- **Async Patent Filings**: Full async support via `AsyncPatentFilingsAPI`
- **Patent Filings Tests**: Unit tests (`tests/test_patent_filings.py`), screener tests, integration tests, and plotting tests
- **Sync Context Manager**: `FinBrainClient` now supports `with FinBrainClient(...) as fb:` and exposes `close()` to release the underlying HTTP session (parity with `AsyncFinBrainClient`)
- **Exception Types**: Dedicated `BadGateway` (502), `ServiceUnavailable` (503), and `GatewayTimeout` (504) exceptions for transient gateway errors
- **Analyst Ratings Plotting**: `fb.plot.analyst_ratings()` — overlay analyst rating actions and price targets on a price chart, with markers grouped and coloured by action category (upgrade/downgrade/initiate/maintain); fills the last remaining ticker-level dataset without a plot method

### Fixed

- **Date parameter handling**: `datetime.datetime` values passed to `date_from`/`date_to` are now truncated to `YYYY-MM-DD` instead of leaking a full ISO timestamp into the API query

### Changed

- **Retry coverage**: Transient gateway errors (502/503/504) are now retried alongside 500, with exponential back-off
- **Internal**: Async endpoint date helper re-exports the synchronous `to_datestr` to keep a single source of truth
- **Internal**: Plotting price-overlay methods now share `_resolve_price_column` and `_to_naive_index` helpers, removing ~250 lines of duplicated validation/timezone boilerplate across the chart methods
- **Tooling**: Added `mypy` static type checking (validating the published `py.typed` surface) to the dev extra and CI; added a sync-client endpoint-parity test; release uploads now use `--skip-existing` for idempotent re-runs

## [0.2.4] - 2026-03-30

### Added

- **Government Contracts Endpoint**: `fb.government_contracts.ticker("LMT")` — fetch U.S. government contract awards with award amounts, agencies, NAICS codes, and descriptions (`/government-contracts/{SYMBOL}`)
- **Government Contracts Screener**: `fb.screener.government_contracts()` — cross-ticker government contracts with summary stats (`/screener/government-contracts`)
- **Government Contracts Plotting**: `fb.plot.government_contracts()` — visualize contract award amounts as bars on a secondary y-axis overlaid on a price chart, with hover details showing agency, NAICS description, and contract description
- **Async Government Contracts**: Full async support via `AsyncGovernmentContractsAPI`
- **Government Contracts Tests**: Unit tests (`tests/test_government_contracts.py`), screener tests, integration tests, and plotting tests

## [0.2.3] - 2026-03-17

### Changed

- **Reddit Mentions Screener**: Moved from `fb.reddit_mentions.screener()` to `fb.screener.reddit_mentions()` for consistency with other screener endpoints
- **Plotting rename**: `fb.plot.reddit_mentions_screener()` renamed to `fb.plot.reddit_mentions_top()` to better reflect the chart's purpose (top N most mentioned tickers)

## [0.2.2] - 2026-03-17

### Added

- **Reddit Mentions Endpoint**: `fb.reddit_mentions.ticker("TSLA")` — fetch per-subreddit mention counts with full timestamps (sampled every 4 hours) (`/reddit-mentions/{SYMBOL}`)
- **Reddit Mentions Screener**: `fb.screener.reddit_mentions()` — cross-ticker Reddit mentions with aggregated totals and per-subreddit breakdowns (`/screener/reddit-mentions`)
- **Reddit Mentions Plotting**: `fb.plot.reddit_mentions()` — stacked bars per subreddit overlaid on a price chart; `fb.plot.reddit_mentions_top()` — horizontal stacked bar chart of top N most mentioned tickers
- **Async Reddit Mentions**: Full async support via `AsyncRedditMentionsAPI`
- **Reddit Mentions Tests**: Unit tests, integration tests, and functional plotting tests
- **Plotting Test Coverage**: Added functional tests for all 11 plotting methods

## [0.2.1] - 2026-03-12

### Added

- **Corporate Lobbying Endpoint**: `fb.corporate_lobbying.ticker("AAPL")` — fetch corporate lobbying filings with income, expenses, registrant details, issue codes, and government entities (`/lobbying/{SYMBOL}`)
- **Corporate Lobbying Plotting**: `fb.plot.corporate_lobbying()` — visualize lobbying spend (income + expenses) as bars on a secondary y-axis overlaid on a price chart, with hover details showing registrant, quarter, income, and expenses
- **Async Corporate Lobbying**: Full async support via `AsyncCorporateLobbyingAPI`
- **Corporate Lobbying Tests**: Unit tests (`tests/test_corporate_lobbying.py`) and integration tests

## [0.2.0] - 2026-03-09

### BREAKING CHANGES

- **v2 API Migration**: SDK now targets FinBrain API v2 (`/v2/` base URL)
- **Authentication**: Switched from `?token=` query parameter to `Authorization: Bearer` header
- **`market` parameter removed**: All per-symbol endpoint methods no longer accept `market` as an argument (v2 API identifies tickers by symbol alone)
  - Affected: `sentiments.ticker()`, `analyst_ratings.ticker()`, `app_ratings.ticker()`, `options.put_call()`, `insider_transactions.ticker()`, `house_trades.ticker()`, `senate_trades.ticker()`, `linkedin_data.ticker()`, and all plotting methods
- **`predictions.market()` removed**: Use `screener.predictions_daily()` or `screener.predictions_monthly()` instead
- **`sentiments.ticker()` `days` parameter removed**: Use `date_from`/`date_to` instead
- **Response envelope**: All v2 responses are wrapped in `{"success": true, "data": ..., "meta": {...}}`. The SDK auto-unwraps this — endpoint methods return just the `data` portion
- **Prediction DataFrame columns**: `main` column renamed to `mid` (matching v2 API)
- **App Ratings DataFrame columns**: Flat columns like `playStoreScore` replaced with nested-then-flattened `ios_score`, `android_score`, `ios_ratingsCount`, `android_ratingsCount`, `android_installCount`
- **Options DataFrame columns**: `callCount`/`putCount` renamed to `callVolume`/`putVolume`
- **LinkedIn DataFrame columns**: `followersCount` renamed to `followerCount`
- **v2 API paths changed**: All endpoint URLs updated (e.g., `/sentiments/{MARKET}/{TICKER}` → `/sentiment/{SYMBOL}`, `/housetrades/` → `/congress/house/`, etc.)
- **Date query parameters**: Internal mapping changed from `dateFrom`/`dateTo` to `startDate`/`endDate` (Python parameter names `date_from`/`date_to` unchanged)
- **Markets response format**: `available.markets()` now returns `[{"name": "S&P 500", "region": "US"}, ...]` instead of `["S&P 500", ...]`

### Added

- **News Endpoint**: `fb.news.ticker("AAPL")` — fetch news articles with sentiment scores (`/news/{SYMBOL}`)
- **Screener Endpoints**: `fb.screener.*` — cross-ticker screening with 11 methods:
  - `sentiment()`, `analyst_ratings()`, `insider_trading()`, `congress_house()`, `congress_senate()`, `news()`, `put_call_ratio()`, `linkedin()`, `app_ratings()`, `predictions_daily()`, `predictions_monthly()`
- **Recent Data Endpoints**: `fb.recent.news()`, `fb.recent.analyst_ratings()` — latest data across all tracked stocks
- **Regions Endpoint**: `fb.available.regions()` — markets grouped by region
- **`limit` parameter**: Added to all per-symbol endpoints and screener/recent endpoints
- **`RateLimitError` exception**: New exception for HTTP 429 responses
- **`error_code` and `error_details` attributes**: Added to `FinBrainError` for v2 structured error responses
- **`client.last_meta`**: Stores the `meta` object from the last API response (contains `timestamp`)
- **Async parity**: All new endpoints have full async counterparts
- **Envelope tests**: `tests/test_envelope.py` dedicated tests for v2 response handling
- **79 unit tests**: Comprehensive test coverage for all v2 endpoints

### Changed

- **Base URL**: `https://api.finbrain.tech/v1/` → `https://api.finbrain.tech/v2/`
- **Error message extraction**: Updated to handle v2 error format `{"error": {"code": "...", "message": "..."}}`
- **Insider transactions date parsing**: Simplified from custom `"%b %d '%y"` format to standard ISO dates
- **All plotting methods**: Updated for v2 column names and removed `market` parameter

## [0.1.8] - 2025-12-27

### Added

- **Senate Trades Endpoint**: `fb.senate_trades.ticker()` - Fetch U.S. Senator trading activity (`/senatetrades/{MARKET}/{TICKER}`)
- **Senate Trades Plotting**: `fb.plot.senate_trades()` - Visualize Senator trades on price charts
- **Async Senate Trades**: Full async support via `AsyncSenateTradesAPI`
- **Python 3.14 Support**: Added to CI test matrix (now testing 3.9-3.14)
- **Senate Trades Tests**: `tests/test_senate_trades.py`

## [0.1.7] - 2025-10-02

### Added

- **Insider Transactions Plotting**: `fb.plot.insider_transactions()` - Overlay insider buy/sell markers on user-provided price charts
- **House Trades Plotting**: `fb.plot.house_trades()` - Visualize U.S. House member trades on price charts
- **Transaction Plotting Example**: `examples/transactions_plotting_example.py` demonstrating integration with various price data sources
- **Plotting Tests**: Extended `tests/test_plotting.py` with 8 new test cases for transaction plotting

### Changed

- **Price Data Flexibility**: Plotting methods now auto-detect multiple price column formats (`close`, `Close`, `price`, `Price`, `adj_close`, `Adj Close`)
- **MultiIndex Support**: Transaction plotting methods now handle yfinance's MultiIndex column format (from `yf.download()`)
- **Timezone Handling**: Automatic timezone normalization to handle timezone-aware price data (e.g., from yfinance)

### Fixed

- **Column Detection**: Fixed `KeyError` when house trades API returns `type` column instead of `transaction`
- **yfinance Compatibility**: Fixed price line not displaying when using `yf.download()` due to MultiIndex columns

## [0.1.6] - 2025-10-02

### Added

- **Async Support**: Full async/await implementation using `httpx`
  - `AsyncFinBrainClient` with context manager support
  - All 9 endpoints have async equivalents
  - Install with: `pip install finbrain-python[async]`
  - Example: `examples/async_example.py`
- **Python 3.13 Support**: Added to CI test matrix (now testing 3.9, 3.10, 3.11, 3.12, 3.13)
- **Async utilities module**: `src/finbrain/aio/endpoints/_utils.py`
- **Sync utilities module**: `src/finbrain/endpoints/_utils.py`
- **Plotting tests**: `tests/test_plotting.py`
- **Async client tests**: `tests/test_async_client.py`
- **Release guide**: `RELEASE.md` with tag conventions

### Changed

- **Tag Convention**: Now using `v` prefix (e.g., `v0.1.6` instead of `0.1.6`)
- **GitHub Actions**: Updated to trigger on `v[0-9]*` tags
- **Code Deduplication**: Consolidated 12 duplicate `_to_datestr()` helpers into 2 utility modules
- **README**: Added async usage section with examples

### Fixed

- **Plotting Error Handling**: `options()` method now raises clear `ValueError` for invalid `kind` parameter instead of `NameError`

### Dependencies

- Added `httpx>=0.24` as optional dependency for async support
- Added `pytest-asyncio` as dev dependency

## [0.1.5] - 2024-09-18

Previous releases...

## [0.1.4] - 2024-06-25

Previous releases...

## [0.1.3] - 2024-06-13

Previous releases...

## [0.1.2] - 2024-06-13

Previous releases...

## [0.1.1] - 2024-06-13

Previous releases...

[0.3.2]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.2.9...v0.3.0
[0.2.1]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.1.8...v0.2.0
[0.1.8]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.1.7...v0.1.8
[0.1.7]: https://github.com/ahmetsbilgin/finbrain-python/compare/v0.1.6...v0.1.7
[0.1.6]: https://github.com/ahmetsbilgin/finbrain-python/compare/0.1.5...v0.1.6
[0.1.5]: https://github.com/ahmetsbilgin/finbrain-python/compare/0.1.4...0.1.5
[0.1.4]: https://github.com/ahmetsbilgin/finbrain-python/compare/0.1.3...0.1.4
[0.1.3]: https://github.com/ahmetsbilgin/finbrain-python/compare/0.1.2...0.1.3
[0.1.2]: https://github.com/ahmetsbilgin/finbrain-python/compare/0.1.1...0.1.2
[0.1.1]: https://github.com/ahmetsbilgin/finbrain-python/releases/tag/0.1.1
