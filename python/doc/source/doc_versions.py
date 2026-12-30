"""Generate the PyData switcher from published directories and a new release."""

import json
import re
import sys
from pathlib import Path

SITE_ROOT = "https://multi-objective.github.io/moocore/python/"


def write_versions(site: Path, published: set[str]) -> None:
    """Stage the version menu and advance stable only for a new highest release."""
    names = published | {p.name for p in site.iterdir() if p.is_dir()}
    stable, *older = sorted(
        (v for v in names if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", v)),
        key=lambda v: tuple(map(int, v.split("."))),
        reverse=True,
    )
    if stable not in published:
        (site / "stable").symlink_to(stable, target_is_directory=True)

    entries = [
        {"version": "dev", "url": f"{SITE_ROOT}dev/"},
        {
            "version": stable,
            "name": f"{stable} (stable)",
            "url": f"{SITE_ROOT}stable/",
            "preferred": True,
        },
    ]
    entries.extend({"version": v, "url": f"{SITE_ROOT}{v}/"} for v in older)
    (site / "versions.json").write_text(
        json.dumps(entries, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    write_versions(Path(sys.argv[1]), set(sys.stdin.read().splitlines()))
