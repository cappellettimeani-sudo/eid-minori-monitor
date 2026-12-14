#!/usr/bin/env python3
"""
Daily check of two public SAML metadata files:

  - Italian eIDAS node SPID proxy: https://idp-proxy.eid.gov.it/idpproxy/spitmetadata
  - App IO backend:                https://app-backend.io.italia.it/metadata

For each file it records: HTTP status, Last-Modified, ETag, size, SHA-256,
number of spid:AgeLimit elements, number of AssertionConsumerService
elements, the XML-DSig DigestValue and the Signature Id.

Outputs (all committed to the repository by the GitHub workflow):
  data/log.csv                 one row per target per run (append-only)
  snapshots/<target>/<timestamp>.xml      raw file from every run (dated evidence)
  snapshots/<target>/<timestamp>.headers  HTTP headers of that run

Note: the eIDAS node server regenerates the XML signature (Id="signature-...") on
every request, so the SHA-256 of the whole file changes on each download even when
nothing else does. "Content" is therefore tracked by the DigestValue (the hash of
the signed content), falling back to SHA-256 when a file has no DigestValue.
  STATUS.md                    human-readable latest status and change history

Standard library only. Never exits with an error because of a failed download:
a failure is logged as a row, so gaps are visible.

Testing without network:
  python3 monitor/check.py --offline eidas_node=path/to/file.xml app_io=path/to/file.xml
"""
import csv
import datetime as dt
import hashlib
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TARGETS = [
    ("eidas_node", "https://idp-proxy.eid.gov.it/idpproxy/spitmetadata"),
    ("app_io", "https://app-backend.io.italia.it/metadata"),
]

FIELDS = [
    "checked_utc", "target", "url", "http_status", "error",
    "last_modified", "etag", "bytes", "sha256",
    "agelimit_count", "acs_count", "digest_value", "signature_id",
    "entity_id", "content_changed", "snapshot",
]

UA = "eid-minori-monitor/1.0 (daily public-metadata check; contact via repository)"


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/xml, text/xml, */*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            headers = "".join(f"{k}: {v}\n" for k, v in r.headers.items())
            return r.status, dict((k.lower(), v) for k, v in r.headers.items()), headers, body, ""
    except urllib.error.HTTPError as e:
        return e.code, {}, "", b"", f"HTTPError {e.code}"
    except Exception as e:  # network errors, timeouts, TLS problems
        return "", {}, "", b"", f"{type(e).__name__}: {e}"[:300]


def analyze(body):
    t = body.decode("utf-8", errors="replace")
    first = lambda pat: (re.findall(pat, t) or [""])[0].strip()
    return {
        "agelimit_count": len(re.findall(r"<(?:[\w.-]+:)?AgeLimit\b", t)),
        "acs_count": len(re.findall(r"<(?:[\w.-]+:)?AssertionConsumerService\b", t)),
        "digest_value": first(r"<(?:[\w.-]+:)?DigestValue>\s*([^<\s]+)\s*<"),
        "signature_id": first(r"<(?:[\w.-]+:)?Signature\b[^>]*\bId=\"([^\"]+)\""),
        "entity_id": first(r"entityID=\"([^\"]+)\""),
    }


def content_key(r):
    return r.get("digest_value") or r.get("sha256") or ""


def last_key(rows, target):
    for r in reversed(rows):
        if r["target"] == target and content_key(r):
            return content_key(r)
    return ""


def read_log(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_status(rows, path):
    now = rows[-1]["checked_utc"] if rows else ""
    out = ["# Status of the age limit in Italy's SPID metadata", "",
           f"Last check: **{now} UTC**. This file is rewritten automatically after every check.", "",
           "| File | Last check | HTTP | spid:AgeLimit | AssertionConsumerService | DigestValue | SHA-256 (first 16) |",
           "|---|---|---|---|---|---|---|"]
    for name, url in TARGETS:
        mine = [r for r in rows if r["target"] == name]
        if not mine:
            continue
        r = mine[-1]
        if r["error"]:
            ok = [x for x in mine if not x["error"]]
            prev = (f" Last successful check: {ok[-1]['checked_utc']}, spid:AgeLimit {ok[-1]['agelimit_count']}."
                    if ok else "")
            err = r["error"].replace("|", "/")[:120]
            out.append(f"| [{name}]({url}) | {r['checked_utc']} | {r['http_status'] or '-'} | "
                       f"download failed ({err}).{prev} | | | |")
        else:
            al = r["agelimit_count"]
            al_txt = f"**missing** (0)" if al == "0" else f"present ({al})"
            out.append(f"| [{name}]({url}) | {r['checked_utc']} | {r['http_status']} | {al_txt} | "
                       f"{r['acs_count']} | `{r['digest_value']}` | `{r['sha256'][:16]}` |")
    out += ["", "## Content history", "",
            "Each line is a distinct version of a file (by DigestValue), with the first and last time the monitor saw it.", ""]
    for name, _ in TARGETS:
        mine = [r for r in rows if r["target"] == name and r["sha256"]]
        if not mine:
            continue
        out.append(f"### {name}")
        out.append("")
        out.append("| First seen (UTC) | Last seen (UTC) | Checks | spid:AgeLimit | DigestValue | Snapshot |")
        out.append("|---|---|---|---|---|---|")
        seen = {}
        order = []
        for r in mine:
            k = content_key(r)
            if k not in seen:
                seen[k] = {"first": r["checked_utc"], "last": r["checked_utc"], "n": 0, "r": r}
                order.append(k)
            seen[k]["last"] = r["checked_utc"]
            seen[k]["n"] += 1
        for k in order:
            v = seen[k]
            snap = v["r"].get("snapshot", "")
            link = f"[first copy]({snap})" if snap else ""
            out.append(f"| {v['first']} | {v['last']} | {v['n']} | {v['r']['agelimit_count']} | "
                       f"`{v['r']['digest_value'] or '(none)'}` | {link} |")
        out.append("")
    fails = [r for r in rows if r["error"]]
    out += ["## Failed downloads", "",
            f"{len(fails)} failed download(s) logged so far. See `data/log.csv` (column `error`).", "",
            "## How to read this", "",
            "* `spid:AgeLimit` is the element that, under AgID's guidelines on minors (Determinazione 133/2022, section 7.2), "
            "a SPID service provider must publish for a service open to minors. Without it, identity providers allow adults only.",
            "* `DigestValue` changes only when the signed content of the metadata changes, so it is the stable way to tell "
            "versions apart. The eIDAS node server regenerates the XML signature on every request, so the SHA-256 of the "
            "whole file and the server's Last-Modified date can change between downloads even when the content does not.",
            "* The full, append-only record is `data/log.csv`. Every change to this repository is timestamped by its git history.",
            ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def main(argv):
    offline = {}
    if len(argv) > 1 and argv[1] == "--offline":
        for a in argv[2:]:
            k, p = a.split("=", 1)
            offline[k] = p
    log_path = os.path.join(ROOT, "data", "log.csv")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    rows = read_log(log_path)
    new_file = not os.path.exists(log_path)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_rows = []
    for name, url in TARGETS:
        if offline:
            if name not in offline:
                continue
            body = open(offline[name], "rb").read()
            status, hdr, hdr_txt, err = "offline", {}, "", ""
        else:
            status, hdr, hdr_txt, body, err = fetch(url)
        row = {k: "" for k in FIELDS}
        row.update({"checked_utc": now, "target": name, "url": url, "http_status": status, "error": err})
        if body and not err:
            sha = hashlib.sha256(body).hexdigest()
            row.update({"last_modified": hdr.get("last-modified", ""), "etag": hdr.get("etag", ""),
                        "bytes": len(body), "sha256": sha})
            row.update(analyze(body))
            prev = last_key(rows + new_rows, name)
            key = content_key(row)
            row["content_changed"] = "first" if not prev else ("yes" if prev != key else "no")
            snap_dir = os.path.join(ROOT, "snapshots", name)
            os.makedirs(snap_dir, exist_ok=True)
            stamp = now.replace(":", "").replace("-", "")
            with open(os.path.join(snap_dir, f"{stamp}.xml"), "wb") as f:
                f.write(body)
            with open(os.path.join(snap_dir, f"{stamp}.headers"), "w", encoding="utf-8") as f:
                f.write(f"# fetched {now} from {url}\n# HTTP {status}\n# sha256 {sha}\n{hdr_txt}")
            row["snapshot"] = f"snapshots/{name}/{stamp}.xml"
        elif not err:
            row["error"] = "empty response"
        new_rows.append(row)
        print(f"{name}: status={row['http_status']} agelimit={row['agelimit_count']} acs={row['acs_count']} "
              f"digest={row['digest_value']} sha256={row['sha256'][:16]} changed={row['content_changed']} {row['error']}")
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for r in new_rows:
            w.writerow(r)
    write_status(rows + [{k: str(v) for k, v in r.items()} for r in new_rows], os.path.join(ROOT, "STATUS.md"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
