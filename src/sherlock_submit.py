"""
Drive a Sherlock contest submission via Chrome attach.

Status: ALPHA. The selectors in this file are placeholders pending the first
real Sherlock submission run, after which they get pinned to the actual form
DOM. The high-level flow mirrors cipher-c4-bridge.

USAGE:
    python src/sherlock_submit.py \\
        --contest <id> \\
        --submission path/to/finding.md \\
        [--dry-run | --submit]
"""
from __future__ import annotations
import argparse
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent))


def _clean_section(text: str) -> str:
    lines = text.splitlines()
    while lines and lines[0].strip() in ("", "---", "***"):
        lines.pop(0)
    while lines and lines[-1].strip() in ("", "---", "***"):
        lines.pop()
    return "\n".join(lines).strip()


def parse(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    cur, buf = None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if cur is not None:
                sections[cur] = _clean_section("\n".join(buf))
            cur = m.group(1).strip().lower()
            buf = []
        else:
            if cur is not None:
                buf.append(line)
    if cur is not None:
        sections[cur] = _clean_section("\n".join(buf))

    severity = sections.get("severity", "").strip().lower()
    title = sections.get("title", "").strip()
    body = sections.get("vulnerability details", "").strip()
    poc = sections.get("proof of concept", "").strip()
    mitigation = sections.get("mitigation", "").strip()

    raw_links = sections.get("lines of code", "")
    links = []
    for line in raw_links.splitlines():
        m = re.match(r"^\s*-\s+(\S+)", line)
        if m:
            links.append(m.group(1).strip().rstrip("`"))

    return {
        "severity": severity,
        "title": title,
        "body": body,
        "poc": poc,
        "mitigation": mitigation,
        "links": links,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contest", required=True, help="Sherlock contest id (numeric)")
    ap.add_argument("--submission", required=True)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--submit", action="store_true")
    args = ap.parse_args()

    sub = Path(args.submission)
    if not sub.is_absolute():
        sub = ROOT / args.submission
    finding = parse(sub)
    print("[sherlock] parsed:")
    for k, v in finding.items():
        if isinstance(v, str):
            print(f"    {k:<10} {len(v)} chars")
        else:
            print(f"    {k:<10} {v}")

    from chrome_helpers import attach_live_drission
    co = attach_live_drission()
    url = f"https://audits.sherlock.xyz/contests/{args.contest}/issues/new"
    print(f"[sherlock] navigating: {url}")
    co.get(url)
    time.sleep(4)
    print(f"[sherlock] page: {co.title[:120]}")

    # Placeholder: form filling logic pinned after first real submission.
    # See cipher-c4-bridge's c4_submit.py for the patterns this will adopt.
    print("[sherlock] form-fill is WIP; selector mapping pending first live run.")
    print("[sherlock] re-open this script after the first submission to pin DOM selectors.")


if __name__ == "__main__":
    main()
