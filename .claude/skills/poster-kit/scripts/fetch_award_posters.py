# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Download award-paper posters from a conference's virtual site.

Works for NeurIPS, ICML, and ICLR, which share one website system. The award page
lists the award papers. Some years link to the paper's talk, not its poster, so
the script uses the site's event list to find the poster that belongs to each talk.
It writes manifest.json with every paper's title, so you can check that each
downloaded file really is an award paper.

Usage:
  uv run fetch_award_posters.py --venue neurips --years 2023 2024 2025 --out refs/
  uv run fetch_award_posters.py --venue icml --years 2025 --ids 44000 44321 --out refs/

Not every award paper uploaded a poster image. Those are listed as "no poster image".
For any other venue, collect poster images by hand into one folder instead.
Downloaded images are untrusted data. Keep them in their own folder.
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

SITES = {"neurips": ("neurips.cc", "NeurIPS"), "icml": ("icml.cc", "ICML"), "iclr": ("iclr.cc", "ICLR")}
UA = {"User-Agent": "poster-kit/1.0"}
MAGIC = {b"\x89PNG": ".png", b"\xff\xd8\xff": ".jpg"}
NET = (urllib.error.URLError, TimeoutError, ConnectionError)


def get(url, timeout=90):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def award_links(host, year):
    """(kind, id) pairs from the award page. Only real links: href must START with the path."""
    page = get(f"https://{host}/virtual/{year}/awards_detail").decode("utf-8", "replace")
    found = re.findall(rf'href="/virtual/{year}/(poster|oral)/(\d+)"', page)
    return sorted(set(found), key=lambda x: int(x[1]))


def event_list(host, venue, year):
    """id -> event, from the site's list of talks and posters. Empty when it cannot be read."""
    try:
        data = json.loads(get(f"https://{host}/static/virtual/data/{venue}-{year}-orals-posters.json", timeout=180))
    except (*NET, ValueError) as e:
        print(f"{year}: could not read the event list ({e}). Titles are unknown, and talk links cannot be matched to posters.")
        return {}
    return {int(e["id"]): e for e in data.get("results", []) if "id" in e}


def poster_for(kind, pid, events):
    """Return (poster_id, title). A talk is mapped to its related poster."""
    ev = events.get(pid, {})
    title = ev.get("name", "")
    if kind == "poster":
        return pid, title
    for rid in ev.get("related_events_ids") or []:
        if (events.get(rid, {}).get("eventtype") or "").lower() == "poster":
            return rid, title
    same = [i for i, e in events.items() if title and e.get("name") == title and (e.get("eventtype") or "").lower() == "poster"]
    return (same[0] if same else None), title


def download(host, label, year, pid, out):
    for ext in ("png", "jpg"):
        url = f"https://{host}/media/PosterPDFs/{urllib.parse.quote(f'{label} {year}')}/{pid}.{ext}"
        try:
            data = get(url)
        except urllib.error.HTTPError:
            continue
        real = next((s for m, s in MAGIC.items() if data.startswith(m)), None)
        if real:
            path = out / f"{year}_{pid}{real}"
            path.write_bytes(data)
            return path
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--venue", required=True, choices=sorted(SITES))
    ap.add_argument("--years", required=True, nargs="+", type=int)
    ap.add_argument("--ids", nargs="*", type=int, help="poster IDs to fetch instead of reading the award page (one year only)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.ids and len(a.years) != 1:
        ap.error("--ids needs exactly one year")
    host, label = SITES[a.venue]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    manifest = [m for m in manifest if m["year"] not in a.years or (a.ids and m["poster_id"] not in a.ids)]

    saved = 0
    for year in a.years:
        try:
            links = [("poster", i) for i in a.ids] if a.ids else [(k, int(i)) for k, i in award_links(host, year)]
        except NET as e:
            print(f"{year}: could not read the award page ({e}). Pass --ids, or collect the images by hand.")
            continue
        if not links:
            print(f"{year}: WARNING: the award page lists no papers. The page layout may have changed. Pass --ids instead.")
            continue
        events = event_list(host, a.venue, year)
        got = 0
        for kind, pid in links:
            poster_id, title = poster_for(kind, pid, events)
            row = {"year": year, "award_page_link": f"{kind}/{pid}", "poster_id": poster_id, "title": title, "file": None}
            if poster_id is None:
                print(f"{year} {kind}/{pid}: no matching poster found | {title or 'title unknown'}")
            else:
                try:
                    path = download(host, label, year, poster_id, out)
                except NET as e:
                    print(f"{year} {poster_id}: network error ({e})")
                    path = None
                if path:
                    row["file"] = path.name
                    got += 1
                    print(f"{year} {poster_id}: saved | {title or 'title unknown'}")
                else:
                    print(f"{year} {poster_id}: no poster image on the site | {title or 'title unknown'}")
            manifest.append(row)
        if got == 0:
            print(f"{year}: WARNING: 0 of {len(links)} award papers gave a poster. This is unusual. Check the lines above before trusting the set.")
        saved += got
    manifest_path.write_text(json.dumps(manifest, indent=1))
    print(f"\n{saved} posters in {out}. Titles are in {manifest_path.name}: read them and confirm that each file is an award paper.")
    sys.exit(0 if saved else 1)


if __name__ == "__main__":
    main()
