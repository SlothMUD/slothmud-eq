#!/usr/bin/env python3
"""Update static/data from the PHP EQ site's JSON export.

Usage: tools/update_data.py [url or file]
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

SOURCE = "https://eq.slothmud.org/?format=json&search=%25&include_hidden=1"
DATA = Path(__file__).resolve().parent.parent / "static" / "data"
MIN_KEPT = 0.95  # stop if the new data has fewer than this share of the current records


def load_source(source):
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=120) as response:
            return json.load(response)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def unique(values):
    return list(dict.fromkeys(value for value in values if value))


def plain(value):
    """Remove the PHP site's display markup, like <span class="red bold">, from text."""
    if isinstance(value, str):
        return html.unescape(re.sub(r"<[^>]*>", "", value))
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def convert_item(item, mobs):
    item = plain(item)
    item.pop("forgeRecipes", None)  # not used by the site
    if item.get("claspsForItem"):
        item["claspsForItem"] = {
            vnum: clasp["OBJECT_SHORT_DESCRIPTION"] for vnum, clasp in item["claspsForItem"].items()
        }
    sources = [mobs[vnum] for vnum in item.get("mobs", []) if vnum in mobs]
    if sources:
        item["mobNames"] = unique(mob["name"] for mob in sources)
        item["areaNames"] = unique(mob["area"] for mob in sources)
    forger = mobs.get(str(item.get("forger", "")))
    if forger:
        item["forgerName"] = forger["name"]
    return item


def check(name, new, old):
    if not new or new < old * MIN_KEPT:
        sys.exit(f"Stopped: only {new} {name}, the site currently has {old}. Nothing was changed.")


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write(path, text):
    if path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def main():
    source = load_source(sys.argv[1] if len(sys.argv) > 1 else SOURCE)
    mobs = source["mobs"]
    items = sorted((convert_item(item, mobs) for item in source["items"]), key=lambda item: int(item["vnum"]))
    used = {vnum for item in items for vnum in item.get("mobs", [])}
    locations = {vnum: mobs[vnum] for vnum in sorted(used, key=int) if vnum in mobs}

    items_path = DATA / "items.json"
    locations_path = DATA / "mob-locations.json"
    old_items = json.loads(items_path.read_text(encoding="utf-8"))["items"]
    old_locations = json.loads(locations_path.read_text(encoding="utf-8"))
    check("items", len(items), len(old_items))
    check("mobs", len(locations), len(old_locations))

    # One record per line keeps the history small and readable
    items_text = '{"count":%d,"items":[\n%s\n]}\n' % (len(items), ",\n".join(map(dump, items)))
    locations_text = "{\n%s\n}\n" % ",\n".join(f"{dump(vnum)}:{dump(mob)}" for vnum, mob in locations.items())
    changed = [write(items_path, items_text), write(locations_path, locations_text)]
    print(f"{len(items)} items, {len(locations)} mobs:", "updated" if any(changed) else "no changes")


if __name__ == "__main__":
    main()
