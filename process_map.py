"""Builds the as-is map from order data. Python 3.8+, standard library only."""
import csv, hashlib, math, statistics, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["order_id", "stage", "elapsed_hours", "owner", "exception"]
# ASSUMPTION: the data has no timestamps or sequence, so this order is assumed.
STAGE_ORDER = ["received", "processing", "shipped", "complete"]

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("missing columns: " + ", ".join(missing))
        rows = [{k: (r[k] or "").strip() for k in FIELDS} for r in reader]
    if not rows:
        raise ValueError("input has no data rows")
    return rows

def hours(value):
    try:
        h = float(value)
    except ValueError:
        return None
    return h if math.isfinite(h) and h >= 0 else None

def check(rows):
    """Return (line, order_id, problem). Nothing is filled in or changed."""
    issues, seen = [], set()
    for n, r in enumerate(rows, start=2):
        for k in FIELDS:
            if not r[k]:
                issues.append((n, r["order_id"], f"missing {k}"))
        if r["elapsed_hours"] and hours(r["elapsed_hours"]) is None:
            issues.append((n, r["order_id"], "elapsed_hours must be a number >= 0"))
        if r["order_id"] in seen:
            issues.append((n, r["order_id"], "duplicate order_id"))
        if r["order_id"]:
            seen.add(r["order_id"])
        if r["stage"] and r["stage"].lower() not in STAGE_ORDER:
            issues.append((n, r["order_id"], f"unknown stage: {r['stage']}"))
    return issues

def build_map(rows, source, digest):
    owners_all = sorted({r["owner"] for r in rows if r["owner"]})
    nodes, table, matrix = [], [], []
    for s in STAGE_ORDER:
        group = [r for r in rows if r["stage"].lower() == s]
        hrs = [h for h in (hours(r["elapsed_hours"]) for r in group) if h is not None]
        own = Counter(r["owner"] for r in group if r["owner"])
        exc = Counter(r["exception"] for r in group if r["exception"].lower() not in ("", "none"))
        n_exc = sum(exc.values())
        med = f"{statistics.median(hrs):g}" if hrs else "n/a"
        mean = f"{statistics.mean(hrs):.1f}" if hrs else "n/a"
        pct = f"{100 * n_exc / len(group):.0f}%" if group else "n/a"
        nodes.append((s, own, len(group), med, n_exc, pct))
        table.append(f"| {s} | {len(group)} | {med} | {mean} | {n_exc} ({pct}) | "
                     f"{', '.join(f'{k} {v}' for k, v in exc.most_common()) or 'none'} |")
        matrix.append(f"| {s} | " + " | ".join(str(own.get(o, 0)) for o in owners_all) + " |")
    total_exc = sum(n[4] for n in nodes)
    worst = max(nodes, key=lambda n: (n[4] / n[2]) if n[2] else 0)
    lines = ["# As-is order fulfillment map", "",
             f"Input: `{source}` (SHA-256 `{digest[:12]}`), {len(rows)} records (synthetic practice data).", "",
             "```mermaid", "flowchart LR"]
    for i, (s, own, c, med, e, pct) in enumerate(nodes):
        split = ", ".join(f"{o.replace('Team ', '')}:{v}" for o, v in sorted(own.items()))
        lines.append(f'  S{i}["{s.title()}<br/>{c} orders<br/>Median {med} h<br/>Exceptions {e} ({pct})<br/>Owners {split}"]')
    for i in range(len(nodes) - 1):
        lines.append(f"  S{i} -->|handoff| S{i+1}")
    lines += ["```", "",
              "Stage order is **assumed** (the data is one snapshot row per order, with no timestamps). "
              "Every stage is worked by several teams, so each arrow is a handoff in the stage sequence, "
              "and the owner can change at any of them.", "",
              "## Stage summary", "",
              "| Stage | Orders | Median hours | Mean hours | Orders with exception | Exception types |",
              "|---|---|---|---|---|---|"] + table
    lines += ["", "## Orders by stage and owner", "",
              "| Stage | " + " | ".join(owners_all) + " |", "|---|" + "---|" * len(owners_all)] + matrix
    lines += ["", "## Observations", "",
              f"- {total_exc} of {len(rows)} orders ({100 * total_exc / len(rows):.0f}%) carry an exception.",
              f"- Highest exception rate: **{worst[0]}** ({worst[5]}).",
              "- No stage has a single owner, so responsibility at each stage is not clear-cut in this data.",
              "- These are descriptions of one snapshot and do not show causes."]
    other = sum(1 for r in rows if r["stage"].lower() not in STAGE_ORDER)
    lines += ["", f"Records not placed on the map (blank or unknown stage): {other}"]
    return "\n".join(lines) + "\n"

def main():
    real = ROOT / "data" / "practice-data.csv"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else real
    rows = load(path)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (out / "as-is-map.md").write_text(build_map(rows, path.name, digest), encoding="utf-8")
    issues = check(rows)
    with open(out / "data-issues.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["line", "order_id", "problem"])
        w.writerows(issues)
    print(f"{path.name}: {len(rows)} records, {len(issues)} issues. Output in output/")

if __name__ == "__main__":
    main()
