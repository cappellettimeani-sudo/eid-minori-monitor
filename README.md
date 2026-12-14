# SPID age-limit monitor

A daily, automatic and publicly verifiable record of whether two Italian SPID service providers
publish the `spid:AgeLimit` element that AgID's guidelines on minors require for services open to
minors:

* the **Italian eIDAS node** (SPID proxy for cross-border login): `https://idp-proxy.eid.gov.it/idpproxy/spitmetadata`
* the **App IO backend**: `https://app-backend.io.italia.it/metadata`

Without that element, SPID identity providers let only adults log in, so Italian SPID holders aged
14 to 17 are rejected.

**Current status: see [STATUS.md](STATUS.md).** Full record: [`data/log.csv`](data/log.csv).
Dated copy of every download: [`snapshots/`](snapshots). Copies from before the monitor started:
[`baseline/`](baseline).

## How it works

Every day at 06:23 UTC a GitHub Actions workflow (`.github/workflows/monitor.yml`) runs
`monitor/check.py`, which:

1. downloads both files;
2. counts `spid:AgeLimit` and `AssertionConsumerService` elements and reads the `DigestValue`;
3. saves the file and its HTTP headers in `snapshots/`;
4. appends a row to `data/log.csv` and rewrites `STATUS.md`;
5. commits the result, so every check is timestamped by the repository history.

A failed download is logged, never skipped. Anyone can repeat a check by opening the two URLs and
searching for `AgeLimit`.

## Setup (once)

1. Create a new repository on GitHub and upload all the files from this folder, keeping the
   folder structure (including the hidden `.github/workflows/` folder).
2. In the repository: **Settings → Actions → General → Workflow permissions** → select
   **Read and write permissions** → Save.
3. **Actions** tab → enable workflows if asked → open **Daily metadata check** → **Run workflow**.
   After about a minute `STATUS.md` and `data/log.csv` should appear.

If GitHub ever pauses the schedule, re-enable it in the Actions tab.
