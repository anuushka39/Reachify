# Reachify --- Startup Discovery & Enrichment Engine

**Open-source project \| Python · FastAPI ecosystem · MySQL**

Reachify's startup collection engine discovers Indian startups from
public data sources, enriches their company records using information
published on their own websites, and stores the results in a single
MySQL table. It is designed to create a structured startup index that
can later support resume-to-startup matching and founder outreach
workflows.

> **Current stage:** MVP collector implementation. The discovery and
> enrichment pipeline is implemented, but live-source coverage,
> extraction accuracy, and end-to-end behaviour still need validation
> with a small pilot dataset.

## What it does

The pipeline follows three stages:

1.  **Seed** --- collect startup candidates from public sources or a
    user-provided CSV.
2.  **Enrich** --- visit each startup's website politely, inspect
    selected internal pages, and extract company and contact
    information.
3.  **Review and export** --- inspect collection statistics and export
    active records to CSV.

## What's implemented

### Startup discovery

-   **Wikidata:** queries Indian enterprise records by incorporation
    year and captures the entity URL as provenance.
-   **Hacker News:** searches recent *Who is hiring?* threads for
    India-related company posts and extracts company websites where
    available.
-   **CSV import:** accepts a local CSV containing company names,
    websites/domains, and optional sector information.
-   **Deduplication:** uses the registered domain as the unique company
    key and fills missing fields when a duplicate is encountered.

### Website enrichment

-   Fetches company homepages and selected internal pages such as About,
    Team, Leadership, Contact, and Careers.
-   Checks `robots.txt`, applies per-host request delays, and restricts
    redirects and page crawling to the startup's registered domain.
-   Extracts product descriptions, likely sector, and technology
    keywords from website text and public job descriptions.
-   Detects public Greenhouse, Lever, and Ashby job-board references and
    uses their public posting endpoints to inspect job text.

### Founder and contact extraction

-   Looks for founder information in JSON-LD structured data and visible
    website text.
-   Stores supporting evidence and the URL where the information was
    found.
-   Collects only email addresses published on the same company domain.
-   Labels email matches as:
    -   **A:** published same-domain address matching a founder-name
        pattern; inbox ownership is not verified.
    -   **B:** published same-domain role/shared inbox, such as `hello@`
        or `founders@`.
-   Checks domain DNS records before storing a selected email. DNS
    resolution does **not** prove that a specific mailbox exists or is
    monitored.

### Storage and reporting

-   Stores startup records in one MySQL table named `startups`.
-   Keeps source names and provenance URLs.
-   Tracks statuses such as `new`, `active`, `dead`, `unreachable`,
    `review`, `js_only`, `moved`, and `blocked`.
-   Provides collection statistics and CSV export of active records.

## Tech stack

-   Python 3
-   SQLAlchemy
-   MySQL / PyMySQL
-   HTTPX and asyncio
-   Trafilatura
-   tldextract
-   dnspython
-   Hacker News public API / Algolia Search API
-   Wikidata SPARQL endpoint

## Project status: what's remaining

The following work is still required before treating the collector as
production-ready:

-   Run a small pilot against a controlled CSV of known startups and
    verify the results manually.
-   Test Wikidata and Hacker News discovery against live APIs, including
    timeouts, rate limits, and intermittent failures.
-   Validate founder extraction across different website layouts;
    heuristic matches can be wrong or incomplete.
-   Validate sector and technology extraction; keyword matches are
    signals, not authoritative classifications.
-   Review `robots.txt` handling and crawler behaviour on real websites,
    and keep request rates conservative.
-   Add focused automated tests for seeding, deduplication, enrichment
    statuses, founder extraction, email selection, and export.
-   Confirm the `DATABASE_URL` points to the intended Reachify database.
    `create_all()` creates missing tables but does not migrate an
    existing table's schema.
-   Add database migrations if the table schema changes.
-   Add a dependency lock or requirements file and document a
    reproducible installation process.
-   Decide and document operational limits for collection size, retries,
    refresh cadence, and source coverage.
-   Integrate the resulting startup index with Reachify's resume
    parsing, relevance ranking, founder review, and email-drafting
    workflow.

**Important:** The collector has not yet been demonstrated to find a
fixed number of startups or verified founder contacts. Source coverage
and extraction yield must be measured during the pilot. Do not treat
inferred or unverified fields as confirmed facts.

## Requirements

Install the Python packages used by the collector:

``` bash
python -m pip install httpx sqlalchemy pymysql tldextract trafilatura dnspython
```

A running MySQL instance and an accessible database are required.

## Configuration

Set the database URL and a contact identifier for the crawler's
User-Agent. Do not commit credentials or API keys.

### PowerShell

``` powershell
$env:DATABASE_URL="mysql+pymysql://USER:PASSWORD@localhost/reachify_db?charset=utf8mb4"
$env:BOT_CONTACT="you@example.com"
```

### macOS / Linux

``` bash
export DATABASE_URL="mysql+pymysql://USER:PASSWORD@localhost/reachify_db?charset=utf8mb4"
export BOT_CONTACT="you@example.com"
```

The script currently has a fallback database URL for local development.
Set `DATABASE_URL` explicitly so it does not connect to an unintended
database.

## Usage

Run commands from the directory containing `collector.py`.

### Create the table

``` bash
python collector.py init
```

This creates the `startups` table if it does not exist. It does not
alter or migrate an existing table.

### Seed from a CSV

``` bash
python collector.py seed csv startups.csv --source manual --limit 20
```

Expected CSV headers include a company-name field (`name`, `company`, or
`startup`) and a website field (`website`, `url`, `domain`, or `site`).
An optional `sector` or `industry` column is supported.

### Seed from public sources

``` bash
python collector.py seed wikidata
python collector.py seed hn
```

`--limit` currently applies to CSV seeding only; it does not cap
Wikidata or Hacker News discovery.

### Enrich a small batch

``` bash
python collector.py enrich --limit 10 --conc 2
```

Start with a small limit and low concurrency. Review the records before
increasing the batch size.

### View statistics and export

``` bash
python collector.py stats
python collector.py export active_startups.csv
```

### Run the full pipeline

``` bash
python collector.py run --limit 20 --conc 2
```

The `run` command performs Wikidata seeding, Hacker News seeding,
enrichment, and statistics. Its `--limit` applies to enrichment only,
not to the number of records discovered by the seeders. Use the
individual commands first when testing.

## Database fields

The `startups` table stores:

-   Identity: `id`, `name`, `domain`, `website`
-   Company profile: `product`, `sector`, `technologies`
-   Founder evidence: `founder_name`, `founder_title`,
    `founder_evidence`
-   Contact details: `email`, `email_grade`, `contact_url`,
    `careers_url`
-   Provenance: `sources`, `source_urls`
-   Collection tracking: `status`, `checked_at`, `created_at`

## Responsible collection

Reachify is intended to use public discovery endpoints and information
published on company-owned websites.

-   Respect website terms, `robots.txt`, and crawl delays.
-   Do not bypass access controls, CAPTCHAs, blocks, or authentication.
-   Do not scrape LinkedIn, Wellfound, Crunchbase, or other restricted
    platforms.
-   Store only publicly published same-domain email addresses.
-   Preserve source URLs and verify important claims before using them.
-   Do not send outreach automatically. Review founder identity,
    relevance, and contact details before any communication.

A source being publicly accessible does not automatically mean every
form of reuse is permitted. Users are responsible for complying with
applicable laws, source terms, and privacy requirements.

## Open-source license

This project is released under the **MIT License**. See the `LICENSE`
file for the license text.

## Contributing

Issues and pull requests are welcome. Please include reproducible steps
for bugs and tests for changes to extraction, source handling, or
database behaviour. Keep collection respectful, evidence-backed, and
transparent.

------------------------------------------------------------------------

Reachify is an evolving project. The current collector builds the
startup data foundation; resume-based matching and the complete founder
outreach workflow are subsequent integration steps.
