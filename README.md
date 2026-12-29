# NSE Global Stock Intelligence — Cloud MVP

A browser-only, cloud-deployable starter application. **You do not need to install anything on your laptop.**

## Deploy using only a browser

1. Create/sign in to a GitHub account.
2. Create a new public or private repository.
3. Upload the contents of this ZIP to the repository (GitHub → Add file → Upload files).
4. Create/sign in to Render at https://render.com.
5. In Render choose **New → Blueprint**, connect the GitHub repository, and approve deployment.
6. Render reads `render.yaml`, installs dependencies on its cloud servers, and deploys the website.
7. Open the `onrender.com` URL provided by Render. Use **Download DOCX** to generate a Word report in the browser.

No Python, Docker, Node, or other software is required on your laptop. The cloud host performs the build.

## What this MVP currently does
- Attempts to load the NSE public equity symbol list.
- Attempts to retrieve indicative NSE ticker quotes through Yahoo Finance's `.NS` symbols.
- Displays available symbols, company names, prices, one-day changes and a transparent illustrative score.
- Generates a downloadable `.docx` snapshot.

## Critical limitations — read before investment use
This is a **starter MVP**, not a global analyst-consensus engine. It does NOT yet collect all brokerage research, hedge-fund research, institutional recommendations or private analyst reports. It does not claim 100% accuracy. Its score is only a simple price-momentum calculation and must not be treated as a Buy/Sell recommendation.

### Source and licensing limitations
- NSE equity-list endpoint is public but access, format and terms can change. Use official NSE data under applicable terms; do not bypass access controls.
- `yfinance` is an unofficial Yahoo Finance interface. Availability, delay, completeness and permitted use are controlled by Yahoo/provider terms. Do not use it as a guaranteed commercial feed.
- SEC EDGAR filings are public, but 13F filings are periodic, delayed disclosures of US institutional holdings—not real-time trade signals and not a comprehensive record of NSE stock recommendations.
- Brokerage reports, hedge-fund research and many institutional datasets are copyrighted or subscription-only. Publicly visible snippets do not grant redistribution rights.
- Free APIs often impose quotas, attribution rules, delayed data, limited coverage or non-commercial restrictions. Review current terms before production deployment.

## Recommended production upgrades
1. Store normalized NSE instruments, price history and source records in managed PostgreSQL.
2. Add permitted official exchange feeds and licensed market-data providers.
3. Add source adapters for public RSS/news, exchange filings, company investor-relations releases and regulatory disclosures.
4. Add analyst recommendation records only where the original source and reuse rights permit it.
5. Deduplicate syndicated articles and cluster multiple pages that repeat one original recommendation.
6. Keep source URL, publisher, author, publication time, capture time, rating, target price, currency, horizon and evidence excerpt.
7. Separate market-data confidence from recommendation-source confidence.
8. Backtest scoring rules using point-in-time data, transaction costs and survivorship-bias controls.
9. Run daily ingestion in a persistent scheduler (Render Cron Job or GitHub Actions) and store results in PostgreSQL.
10. Add monitoring, retries, source freshness alerts, audit logs and a manual review queue.

## Free cloud hosting caveat
Render and similar providers may change free-plan eligibility, sleeping behavior, resource limits and database retention. A free web instance may sleep and may not be suitable for reliable daily scheduled ingestion. A production system may need a paid always-on instance, persistent database and licensed data feeds. Check current provider pricing and terms before deployment.

## API
- `GET /api/dashboard`
- `GET /api/search?q=RELIANCE`
- `GET /api/report.docx`
- `GET /health`

License: MIT for this starter code. Third-party data remains subject to its own terms.
