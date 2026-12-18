# TraceLock — LLP CSC / BtB Forensics & Fuzzy SAIB 2026-11 Screener

**Live browser-local tool (zero file upload, zero signup to test):** https://llp-tracelock.panjinrun.workers.dev

Standard Excel `VLOOKUP` fails on dirty scanned aircraft engine records — it misses `O↔0`, `I↔1↔l`, `S↔5`, `B↔8`, `G↔6`, `Z↔2`, stripped dashes, and Cyrillic/Greek homoglyphs. That leaves operators and traders blind to both:

1. **Stolen un-mutilated parts** under **FAA SAIB 2026-11** (June 8, 2026) / **EASA Alert OC-EASA-2026002221** (March 26, 2026) — 625 serialized + ~9,740 non-serialized CFM56-5B/-7B, V2500, PW1100G, and RB211-535E4 parts diverted before mutilation in Spain (Jan 2026), plus **AOG Technics** (`OC-EASA-2023004901` / FAA UPN `2023-AAE-EHL-20230801-713`).
2. **Broken or mis-linked LLP disk sheets** under **IATA GM LLP & TCC Traceability Documentation, Edition 2 (September 2026)** (*Current Status Confirmation / CSC*), **14 CFR §43.10**, **EASA M.A.305(d)&(e)**, and **FAA AC 43-9D (Sept 22, 2025 / Editorial Update Apr 30, 2026)**.

## What's Inside (Open-Source MIT Core)

- `tracelock_core.py` — Zero-dependency Python CLI & library:
  - Unicode NFKC + Cyrillic/Greek homoglyph folding & OCR confusion-matrix skeleton (`O/0/Q/D`, `I/1/L`, `S/5`, `B/8`, `G/6`, `Z/2`, `U/V`) + weighted Damerau-Levenshtein 1-edit matcher
  - **BYOD Watchlist support**: bring your own licensed copy of EASA's `143427.xlsx` / `143445.xlsx` CSV export (this repo does **not** redistribute EASA's restricted attachments)
  - Chronological **CSC / BtB cycle-math verifier** (catches negative CSN/TSN deltas, life-limit overruns, thrust-rating shifts, interval gaps, and proposes cross-row dirty-serial bridges — **never invents missing cycles**)
  - **FAA AC 43-9D §23.6.2 & BASA/TIP validator** (US–EU MAG dual-release Block 12 wording, dual Block 14a checkboxes, Block 14c entity cert vs personal A&P trap, Block 14e `dd/mmm/yyyy`, CAAC AAC-038 reminders)
  - SHA-256 tamper-evident JSON binder commitment
- `PROVENANCE.json` — SHA-256 digests of primary regulatory PDFs used to ground the rules.
- `test_core.py` — Deterministic unit tests verifying homoglyph spoof, OCR lookalike, AOG Technics flag, cycle regression, thrust-rating shift, and AC 43-9D dual-release checks.

## Quickstart

```bash
python3 test_core.py
python3 tracelock_core.py --demo
```

## Live REST API (Edge Worker)

- `GET  https://llp-tracelock.panjinrun.workers.dev/api/health`
- `GET  https://llp-tracelock.panjinrun.workers.dev/api/rules`
- `POST https://llp-tracelock.panjinrun.workers.dev/api/screen`
- `POST https://llp-tracelock.panjinrun.workers.dev/api/audit-csc`
- `POST https://llp-tracelock.panjinrun.workers.dev/api/check-arc`

## Pro / Managed Rescue

- **Browser-local Pro License ($49 one-time):** Unlimited 10,000+ row batch XLSX screening (multi-sheet `143427.xlsx` + `143445.xlsx`) & printable DAR/Part-CAMO binder — https://www.creem.io/product/prod_4YSiAwAFyh8dhvx6zUpKBJ
- **24h Dirty-Scan Rescue Audit ($199 / engine pack, up to 500 scanned multi-language pages):** Free 1-page redacted sample proof first (`panjinrun@gmail.com`) — https://www.creem.io/product/prod_2QrjoxyF73zmxebwwByogM

## Compliance Boundary

Deterministic pre-audit engineering screening aid only. **Not** legal advice, **not** an Authorized Release Certificate, and **not** a substitute for authorized certifying staff, DAR, or Part-CAMO sign-off.

## License

MIT
