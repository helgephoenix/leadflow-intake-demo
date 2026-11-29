# LeadFlow — credential-free intake automation (portfolio demo)

A self-contained Python demo for lead intake, validation, duplicate suppression, priority routing, SQLite persistence and CSV export. Uses only the Python standard library; runs on a local computer, without a cloud server, subscriptions, or paid APIs.

### Start and test

    python -m unittest -v test_leadflow.py
    python leadflow.py --db demo.db serve --port 8765

Sample request:

    curl -X POST http://127.0.0.1:8765/leads -H "Content-Type: application/json" -d "{\"name\":\"Sample\",\"email\":\"sample@example.org\",\"source\":\"web\",\"budget_usd\":700}"

    python leadflow.py --db demo.db export leads.csv

The POST endpoint returns 201 for a new lead and 200 for an email+source duplicate. GET /health shows counts. High-priority leads create **unsent** outbox events.

### Request a small paid automation pilot

This project is a **tested, synthetic portfolio demonstration**, not a production installation or evidence of prior paid-client delivery.

For a paid first milestone, a client can request one intake source connected to one approved destination (CRM, Airtable, Google Sheets or an API). The agreed deliverables can include input validation, idempotent duplicate handling, error logging, a reproducible test, and a written handover. The exact quotation depends on the real payload, requirements, and deployment constraints.

- **Services and indicative fixed-price pilots:** [Mira Val — Paid Pilots](https://github.com/helgephoenix/mira-val-python-data-quality/blob/main/PAID_PILOTS.md)
- **Live fictional example:** [Mail-to-Sheet interactive demo](https://helgephoenix.github.io/mira-val-python-data-quality/mail-sheet-pilot/)
- **Request a quote:** [miravaloff@gmail.com](mailto:miravaloff@gmail.com?subject=Automation%20pilot%20quote)

In the enquiry, specify only the workflow problem, approximate input volume, desired output, deadline and budget. Do not email account credentials, client records or production secrets. Any real-data handling, milestone price, access scope and payment terms require separate approval.

### Transparency and safety

This is an independently tested **demonstration**, not a claim of prior paying-client delivery. The web server binds to 127.0.0.1, **not the internet**, and does not send real email/SMS or contact a CRM. Data is stored in local SQLite; only synthetic records should be used for tests. A live deployment would need authentication, HTTPS, PII retention policies, consent, rate limits, secrets storage, and monitoring.

For a quote, use the contact link above. A public GitHub issue is appropriate only for a technical bug without private details.

### Download a verified offline bundle

On the [GitHub Actions page](https://github.com/helgephoenix/leadflow-intake-demo/actions), open a successful **Python standard-library tests** workflow run and download the `LeadFlow-offline-v0.2.0` artifact. GitHub may require you to sign in to download workflow artifacts.

The ZIP is source-only and contains five allowlisted files plus `MANIFEST.json` with SHA-256 checksums; it never includes SQLite databases, customer records, API keys, `.env` files, or a public server. First use Python's built-in ZIP integrity check, then extract the archive into a new empty directory. From that directory, with the original ZIP retained one level above:

```bash
# Before extraction:
python -m zipfile -t LeadFlow-offline-v0.2.0.zip
# After extraction, in the new folder:
python -B build_release.py --verify ../LeadFlow-offline-v0.2.0.zip
python -B -m unittest -v test_leadflow.py
python -B leadflow.py --db demo.db serve --port 8765
```

The manifest verifier checks every source checksum, exact member list and ZIP integrity. The build normalizes text to LF for reproducible Windows/Linux artifacts. The service remains bound to local loopback only; this is **not** an authenticated hosted deployment.
