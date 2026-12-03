"""Compare per-test call times of two pytest JUnit XML files: python3 compare_durations.py baseline.xml current.xml

Exit 1 when a test got slower than +30 % and +3 s, or failed; prints a table of the changed tests.
"""
import sys
import xml.etree.ElementTree as ET

RATIO, SECONDS = 1.30, 3.0


def times(path: str) -> dict[str, tuple[float, bool]]:
    result = {}
    for case in ET.parse(path).iter("testcase"):
        failed = any(child.tag in ("failure", "error") for child in case)
        result[f"{case.get('classname')}::{case.get('name')}"] = (float(case.get("time", 0)), failed)
    return result


def main(baseline_path: str, current_path: str) -> int:
    baseline, current = times(baseline_path), times(current_path)
    worse = []
    for name, (now, failed) in sorted(current.items()):
        before = baseline.get(name, (None, False))[0]
        slower = before is not None and now > before * RATIO and now - before > SECONDS
        if failed or slower:
            worse.append((name, before, now, "FAILED" if failed else "slower"))
    total_before = sum(t for t, _ in baseline.values())
    total_now = sum(t for t, _ in current.values())
    print(f"total {total_before:.1f} s -> {total_now:.1f} s ({len(current)} tests)")
    for name, before, now, why in worse:
        print(f"  {why:6} {before if before is not None else float('nan'):7.1f} s -> {now:7.1f} s  {name}")
    return 1 if worse else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
