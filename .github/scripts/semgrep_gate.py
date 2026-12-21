"""Fail when a Semgrep SARIF file holds an ERROR-severity result."""
import json
import pathlib
import sys


def blocking(sarif):
    found = []
    for run in sarif.get("runs", []):
        rules = {r.get("id"): r for r in run.get("tool", {}).get("driver", {}).get("rules", [])}
        for res in run.get("results", []):
            lvl = res.get("level") or rules.get(res.get("ruleId"), {}).get(
                "defaultConfiguration", {}
            ).get("level")
            if lvl == "error":
                loc = (res.get("locations") or [{}])[0].get("physicalLocation", {})
                f = loc.get("artifactLocation", {}).get("uri", "?")
                ln = loc.get("region", {}).get("startLine", "?")
                found.append(f"{f}:{ln}  {res.get('ruleId')}")
    return found


def main(path, report_only=False):
    p = pathlib.Path(path)
    if not p.exists():
        # Fail closed: Semgrep ran with --no-error, so a missing file means it crashed.
        print("no SARIF produced: Semgrep did not finish")
        return 1
    found = blocking(json.loads(p.read_text()))
    if found:
        print(f"{len(found)} ERROR-severity Semgrep finding(s):")
        for b in found:
            print("  -", b)
        return 0 if report_only else 1
    print("no ERROR-severity Semgrep findings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--report-only" in sys.argv))
