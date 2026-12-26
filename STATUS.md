# Status of the age limit in Italy's SPID metadata

Last check: **2026-12-26T13:28:43Z UTC**. This file is rewritten automatically after every check.

| File | Last check | HTTP | spid:AgeLimit | AssertionConsumerService | DigestValue | SHA-256 (first 16) |
|---|---|---|---|---|---|---|
| [eidas_node](https://idp-proxy.eid.gov.it/idpproxy/spitmetadata) | 2026-12-26T13:28:43Z | 403 | download failed (HTTPError 403). Last successful check: 2026-12-25T14:05:11Z, spid:AgeLimit 0. | | | |
| [app_io](https://app-backend.io.italia.it/metadata) | 2026-12-26T13:28:43Z | 200 | **missing** (0) | 1 | `GRxxuSiJa5tsQ11p01Vtoo/QgTCAM/GKCGoVtap+ieA=` | `1f26fbfb308a5e12` |

## Content history

Each line is a distinct version of a file (by DigestValue), with the first and last time the monitor saw it.

### eidas_node

| First seen (UTC) | Last seen (UTC) | Checks | spid:AgeLimit | DigestValue | Snapshot |
|---|---|---|---|---|---|
| 2026-12-17T13:30:41Z | 2026-12-25T14:05:11Z | 3 | 0 | `TrmWXmWS3bkthor3wLEBxXWMTiC71G7kDQT3ckbM58E=` | [first copy](snapshots/eidas_node/20261217T133041Z.xml) |

### app_io

| First seen (UTC) | Last seen (UTC) | Checks | spid:AgeLimit | DigestValue | Snapshot |
|---|---|---|---|---|---|
| 2026-12-14T01:25:31Z | 2026-12-26T13:28:43Z | 14 | 0 | `GRxxuSiJa5tsQ11p01Vtoo/QgTCAM/GKCGoVtap+ieA=` | [first copy](snapshots/app_io/20261214T012531Z.xml) |

## Failed downloads

11 failed download(s) logged so far. See `data/log.csv` (column `error`).

## How to read this

* `spid:AgeLimit` is the element that, under AgID's guidelines on minors (Determinazione 133/2022, section 7.2), a SPID service provider must publish for a service open to minors. Without it, identity providers allow adults only.
* `DigestValue` changes only when the signed content of the metadata changes, so it is the stable way to tell versions apart. The eIDAS node server regenerates the XML signature on every request, so the SHA-256 of the whole file and the server's Last-Modified date can change between downloads even when the content does not.
* The full, append-only record is `data/log.csv`. Every change to this repository is timestamped by its git history.
