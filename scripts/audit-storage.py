#!/usr/bin/env python3
"""Non-destructive repository storage audit for Alidedeoglu Arsivi.

Never deletes or edits archival sources, maps, catalogue rows or publication assets.
Uses git's tracked file list; reports current working-tree bytes (not Git history or billing).
"""
import argparse
import hashlib
import json
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "catalog/storage_audit_report.json"
RAW_GENERATED = "catalog/sulale_tum_arsiv.ndjson"


def tracked_files():
    proc = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, stdout=subprocess.PIPE)
    return [ROOT / path.decode("utf-8") for path in proc.stdout.split(b"\0") if path]


def audit():
    entries = []
    groups = defaultdict(lambda: {"files": 0, "bytes": 0})
    equal_sizes = defaultdict(list)
    for p in tracked_files():
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        size = p.stat().st_size
        group = rel.split("/", 1)[0] if "/" in rel else "(root)"
        groups[group]["files"] += 1
        groups[group]["bytes"] += size
        entries.append({"path": rel, "bytes": size})
        if size:
            equal_sizes[size].append((p, rel))
    duplicates = []
    # Hash only equal-size candidates to avoid re-reading large archive files.
    for candidates in equal_sizes.values():
        if len(candidates) < 2:
            continue
        hashes = defaultdict(list)
        for p, rel in candidates:
            digest = hashlib.sha256()
            with p.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
            hashes[digest.hexdigest()].append(rel)
        for sha256, paths in hashes.items():
            if len(paths) > 1:
                duplicates.append({"paths": sorted(paths), "bytes_per_file": candidates[0][0].stat().st_size,
                                   "sha256": sha256})
    return {
        "schema": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "measurement": "current tracked working tree only; excludes Git history and account quotas",
        "file_count": len(entries),
        "total_bytes": sum(x["bytes"] for x in entries),
        "groups": dict(sorted(groups.items(), key=lambda pair: -pair[1]["bytes"])),
        "largest_files": sorted(entries, key=lambda x: -x["bytes"])[:30],
        "duplicate_contents": sorted(duplicates, key=lambda x: -x["bytes_per_file"]),
        "redundant_raw_compiled_family_catalog_present": (ROOT / RAW_GENERATED).exists(),
        "archive_sources_modified": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default=str(REPORT))
    args = parser.parse_args()
    result = audit()
    output = Path(args.report)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in
                     ("file_count", "total_bytes", "redundant_raw_compiled_family_catalog_present")},
                     ensure_ascii=False))
    if result["redundant_raw_compiled_family_catalog_present"]:
        raise SystemExit("Redundant generated uncompressed family catalog detected; source catalogues preserved")
