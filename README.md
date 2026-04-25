# cipher-sherlock-bridge

> Chrome-attached automation for filing and tracking submissions on [Sherlock](https://audits.sherlock.xyz/). Sibling to [cipher-c4-bridge](https://github.com/cryptomotifs/cipher-c4-bridge) and [cipher-cantina-bridge](https://github.com/cryptomotifs/cipher-cantina-bridge).

Part of the [cipher-stack](https://github.com/cryptomotifs?tab=repositories&q=cipher-) family — solo-dev tooling for security researchers and Solana builders. Built for the [Solana Frontier hackathon 2026](https://www.colosseum.com/frontier).

## Status

**Alpha.** The c4 bridge has shipped and filed real Code4rena Monetrix submissions in production; this Sherlock bridge ports the same pattern to Sherlock's contest form. Initial release covers the standard Sherlock contest submission flow (issue authorship + escalation watching).

## Why

Sherlock contests run for tightly-bound windows (typically 7–30 days) with prize pools from $50K to $1.5M+. The submission UX is good for one finding but tedious when filing several within a single contest window — and the *escalation* phase (where Senior wardens review and dispute Lead Senior's decisions) demands frequent dashboard polling.

This bridge automates both: file submissions from a Markdown template, and watch your live submissions for escalation events.

## What it does

```bash
# Author your finding using the cipher-stack template
$EDITOR my-finding.md

# Dry-fill the Sherlock contest form (sees what would be sent without submitting)
python src/sherlock_submit.py \
  --contest 1260 \
  --submission my-finding.md \
  --dry-run

# Ship it
python src/sherlock_submit.py \
  --contest 1260 \
  --submission my-finding.md \
  --submit
```

A daemon watches your live submissions for triage / escalation events:

```bash
python src/sherlock_monitor.py daemon --interval 1800
```

## Install

```bash
pip install drissionpage psutil
```

You also need a Chrome with remote-debugging enabled and a Sherlock account signed in. See [the setup notes in cipher-c4-bridge](https://github.com/cryptomotifs/cipher-c4-bridge#install) for the Chrome `--remote-debugging-port` invocation; it works the same here.

## Submission template

See [`docs/SUBMISSION_TEMPLATE.md`](docs/SUBMISSION_TEMPLATE.md). The fields map to the Sherlock issue form one-for-one:

| Markdown header | Sherlock form field |
|---|---|
| `## Severity` | severity selector (High / Medium / Low) |
| `## Title` | summary input |
| `## Lines of code` | scope-evidence URLs (GitHub permalinks) |
| `## Vulnerability details` | description body |
| `## Proof of Concept` | PoC body |
| `## Mitigation` | (appended to body if Sherlock has no separate field) |

## Roadmap

- [x] Repo scaffolding + reusable Chrome attach helper.
- [ ] Form-field mapping for the Sherlock issue form (currently in WIP — depends on running a first submission to validate selectors).
- [ ] Severity selector handler (High / Medium / Low / Informational).
- [ ] Multi-link "lines of code" field — Sherlock supports several scope URLs per issue.
- [ ] Triage + escalation monitor — same diff approach as `cipher-c4-bridge`'s `c4_monitor.py`, with a special-case watch for "escalated" status.
- [ ] Hats Finance sibling.

## Active Sherlock contests at the time of writing (2026-04-25)

| Contest | Pool | Stack | End |
|---|---|---|---|
| [XRP Ledger - April 2026](https://audits.sherlock.xyz/contests/1260) | 550,000 RLUSD | C++ (rippled) | 2026-04-27 |

(Cipher-stack snapshot via `cipher-x402-mcp`'s `audit_comp_live_listings` tool.)

## License

MIT.

---

*Built solo by [@cryptomotifs](https://github.com/cryptomotifs). Cipher-stack family for Solana Frontier 2026.*
