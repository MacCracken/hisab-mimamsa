"""The upstream ledger (port plan §10) against the code and the upstream repositories.

    python3 -I -B scripts/upstream_ledger.py [--check]
    python3 -I -B scripts/upstream_ledger.py --self-test

§10's table has one row a gap: | Ln | upstream | request | existing issue | status |. A status begins with `open` or `closed`, bold
or not. An issue is written as its file's name, `<date>-<slug>`, and is one of the upstream's docs/development/issues/. The rules:

1. every `UPSTREAM(Ln)` note in src/ or scripts/ names an open row, so no stand-in outlives its gap or goes unrecorded;
2. an open row names an issue, and it is still open there: one moved to `archived/` is closed, and its row must say so. A closed
   row's issue, where it has one, is in `archived/`. Without the checkout beside this one (CI) this is reported as unverified;
3. no row is listed twice.

(brahmanda 2.0.0's script, for this plan's columns.)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs" / "development" / "hisab-mimamsa-port-plan.md"
NOTE = re.compile(r"UPSTREAM\((L\d+)\)")
ISSUE = re.compile(r"`(\d{4}-\d{2}-\d{2}-[a-z0-9-]+)(?:\.md)?`")


def rows_of(plan):
    """({id: (upstream, status, [issue])}, problems)."""
    rows, problems = {}, []
    for line in plan[plan.index("## 10. Upstream"):plan.index("## 11. ")].splitlines():
        if not re.match(r"\| L\d+ \|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rid, last = cells[0], cells[-1].lstrip("*").lower()
        status = next((s for s in ("open", "closed") if last.startswith(s)), None)
        if rid in rows:
            problems.append(f"{rid} is listed twice")
        if status is None or len(cells) != 5:
            problems.append(f"{rid}: its status is neither open nor closed, or it has not five columns")
        rows[rid] = (cells[1], status, ISSUE.findall(line))
    return rows, problems


def check(plan, src, where):
    """(rows, problems, how many unverified) of a plan's text, {file: text} and `where(repo, issue)`: "open", "archived", "missing",
    or None where there is no checkout."""
    rows, problems = rows_of(plan)
    if not rows:
        problems.append("§10 has no row")
    for path, text in sorted(src.items()):
        for n, line in enumerate(text.splitlines(), 1):
            problems += [f"{path}:{n}: UPSTREAM({r}) names no open row" for r in NOTE.findall(line)
                         if rows.get(r, (None, None))[1] != "open"]
    unverified = 0
    for rid, (repo, status, issues) in rows.items():
        if status == "open" and not issues:
            problems.append(f"{rid} is open and names no issue")
        for name in issues:
            got = where(repo, name)
            unverified += got is None
            if got == "missing":
                problems.append(f"{rid}: no {name} in {repo}")
            elif status == "open" and got == "archived":
                problems.append(f"{rid}: {name} is archived in {repo}: closed, so the row and its stand-in are due a look")
            elif status == "closed" and got == "open":
                problems.append(f"{rid}: the row is closed and {name} is still open in {repo}")
    return rows, problems, unverified


def upstream(repo, name):
    d = ROOT.parent / repo / "docs" / "development" / "issues"
    if not d.is_dir():
        return None
    return "open" if (d / f"{name}.md").exists() else "archived" if (d / "archived" / f"{name}.md").exists() else "missing"


def self_test():
    def plan(*rows): return "## 10. Upstream ledger\n" + "\n".join(rows) + "\n## 11. Risks\n"
    a = "| L1 | ganita | an ask | `2026-01-01-an-issue` | open in ganita 1.0 |"
    b = "| L2 | hisab | another | `2026-01-02-done` | **closed in 3.6.0** |"
    c = "| L3 | hisab | a third | none | **closed in 3.6.0** |"
    here = lambda r, n: "open" if n.endswith("an-issue") else "archived"           # noqa: E731
    cases = [((plan(a, b, c), {"src/x.cyr": "# UPSTREAM(L1)"}, here), 0),
             ((plan(a, b, c), {"src/x.cyr": "# UPSTREAM(L2)"}, here), 1),            # a note on a closed row
             ((plan(a, b), {"src/x.cyr": "# UPSTREAM(L9)"}, here), 1),
             ((plan(a, a), {}, here), 1), ((plan(a.replace("open in", "maybe in")), {}, here), 1),
             ((plan(a.replace("| an ask ", "")), {}, here), 1),                       # four columns
             ((plan(a.replace("`2026-01-01-an-issue`", "none")), {}, here), 1),       # open, and no issue
             ((plan(), {}, here), 1),
             ((plan(a), {}, lambda r, n: "archived"), 1), ((plan(a), {}, lambda r, n: "missing"), 1),
             ((plan(b), {}, lambda r, n: "open"), 1), ((plan(a, b, c), {}, lambda r, n: None), 0)]
    for k, (args, want) in enumerate(cases):
        got = check(*args)[1]
        assert len(got) == want, (k, got)
    assert check(plan(a, c), {}, here)[0] == {"L1": ("ganita", "open", ["2026-01-01-an-issue"]), "L3": ("hisab", "closed", [])}
    print(f"upstream_ledger --self-test: ok ({len(cases) + 1} cases)")
    return 0


def main(argv):
    if argv[1:] == ["--self-test"]:
        return self_test()
    src = {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8")
           for p in sorted([*(ROOT / "src").rglob("*.cyr"), *(ROOT / "scripts").rglob("*.py")]) if p.name != "upstream_ledger.py"}
    rows, problems, unverified = check(PLAN.read_text(encoding="utf-8"), src, upstream)
    for rid, (repo, status, issues) in rows.items():
        notes = sum(len(re.findall(rf"UPSTREAM\({rid}\)", t)) for t in src.values())
        print(f"  {rid} {repo} {status}: {', '.join(issues) or 'no issue file'}; {notes} notes")
    for p in problems:
        print("  PROBLEM: " + p)
    print(f"upstream ledger: {len(rows)} rows, {len(problems)} problems"
          + (f"; {unverified} issues unverified (no checkout beside this one)" if unverified else ""))
    return 1 if problems and argv[1:] == ["--check"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
