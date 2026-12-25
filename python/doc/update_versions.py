"""Update versions.json for PyData Sphinx Theme version switcher."""

import argparse
import json
import subprocess
from pathlib import Path

SITE_CONFIG = json.loads(
    (Path(__file__).resolve().parent / "site.json").read_text(encoding="utf-8")
)
BASE = SITE_CONFIG["html_site_root"]

REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url=stable/">
  <link rel="canonical" href="stable/">
  <title>Redirecting to stable documentation</title>
</head>
<body>
  <p>Redirecting to <a href="stable/">stable documentation</a>.</p>
</body>
</html>
"""


def load_existing_versions() -> list[dict]:
    """Load existing version entries from gh-pages."""
    subprocess.run(["git", "fetch", "origin", "gh-pages"], check=True)
    result = subprocess.run(
        ["git", "show", "origin/gh-pages:python/versions.json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return []
    data = json.loads(result.stdout)
    return data if isinstance(data, list) else []


def update_versions(version: str) -> None:
    """Update versions.json with the given documentation version."""
    base = BASE
    data = load_existing_versions()
    if version == "dev":
        entry = {"name": "dev", "version": "dev", "url": base + "dev/"}
    else:
        entry = {
            "name": f"{version} (stable)",
            "version": version,
            "url": f"{base}stable/",
            "preferred": True,
        }
        for item in data:
            if isinstance(item, dict):
                item.pop("preferred", None)
                if item.get("version") and (
                    item.get("url", "").endswith("/stable/")
                    or item.get("name", "").endswith(" (stable)")
                ):
                    item["name"] = item["version"]
                    item["url"] = f"{base}{item['version']}/"

    updated = [
        item
        for item in data
        if not (isinstance(item, dict) and item.get("version") == version)
    ]
    if version == "dev":
        updated.insert(0, entry)
    else:
        insert_at = 1 if (updated and updated[0].get("version") == "dev") else 0
        updated.insert(insert_at, entry) 
        
    out_dir = Path("versions_meta")
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "versions.json").open("w", encoding="utf-8") as f:
        json.dump(updated, f, indent=2)
        f.write("\n")

    has_stable = any(
        isinstance(item, dict) and item.get("preferred") for item in updated
    )
    if has_stable:
        (out_dir / "index.html").write_text(REDIRECT_HTML, encoding="utf-8")


def main() -> None:
    """Parse the target version and update versions.json."""
    parser = argparse.ArgumentParser(
        description="Update versions.json for PyData Sphinx Theme version switcher."
    )
    parser.add_argument(
        "version", help="Documentation version to add or update."
    )
    args = parser.parse_args()
    update_versions(args.version)


if __name__ == "__main__":
    main()

BASE = "https" + "://multi-objective.github.io/moocore/python/"
