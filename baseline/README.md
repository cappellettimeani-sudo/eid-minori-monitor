# Baseline: copies saved before the monitor started

These files were downloaded before this repository existed. They are kept here, unchanged, so the
monitor's daily record starts from a documented history. "Content" is identified by the
`DigestValue` (hash of the signed content). The eIDAS node server regenerates the XML signature
on every request, so the SHA-256 of the whole file differs between downloads of the same content.

| File | Downloaded | DigestValue | spid:AgeLimit | AssertionConsumerService | SHA-256 of the file |
|---|---|---|---|---|---|
| `2026-10-28_eidas_node_before_republication.xml` | 28 Oct 2026 | `Bop++7tgFpPYHEQcydfK43GB9cr3AQqUxNdpmYo/EU0=` | 0 | 1 | `e6f64d2778d5dc89911ac3e14d2a90d26f8201f8144f611595760f3ed206d655` |
| `2026-10-31_eidas_node_republished_29-10.xml` | 31 Oct 2026 | `TrmWXmWS3bkthor3wLEBxXWMTiC71G7kDQT3ckbM58E=` | 0 | 1 | `20b2ddd2b69477526013713c89fb678004e7c0bb97ae7318effbb161f560189c` |
| `2026-11-04_eidas_node.xml` | 4 Nov 2026 | `TrmWXmWS3bkthor3wLEBxXWMTiC71G7kDQT3ckbM58E=` | 0 | 1 | `fb5a994c0446f9257b707d66cd171ba0a9640796c31bef24eab3ba43b1d3648d` |
| `2026-11-04_app_io.xml` | 4 Nov 2026 | `GRxxuSiJa5tsQ11p01Vtoo/QgTCAM/GKCGoVtap+ieA=` | 0 | 1 | `1f26fbfb308a5e12b66d985fec308fdb5b66a04fe37fed46ca5884da40975585` |
| `2026-12-14_eidas_node.xml` (+ `.headers`) | 14 Dec 2026, 00:39:51 GMT | `TrmWXmWS3bkthor3wLEBxXWMTiC71G7kDQT3ckbM58E=` | 0 | 1 | `f00fb47919868413164adb867c33fd48469b81255969320c4efdd5fb0b92152b` |
| `2026-12-14_app_io.xml` (+ `.headers`) | 14 Dec 2026, 00:39:51 GMT | `GRxxuSiJa5tsQ11p01Vtoo/QgTCAM/GKCGoVtap+ieA=` | 0 | 1 | `1f26fbfb308a5e12b66d985fec308fdb5b66a04fe37fed46ca5884da40975585` |

The App IO file of 14 December 2026 is byte-for-byte identical to the one of 4 November 2026.

URLs: `https://idp-proxy.eid.gov.it/idpproxy/spitmetadata` (Italian eIDAS node, SPID proxy) and
`https://app-backend.io.italia.it/metadata` (App IO backend).
