#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Fill the station database from Indonesian Wikipedia: a short summary and one freely licensed picture per station.
Needs internet access to id.wikipedia.org, commons.wikimedia.org and upload.wikimedia.org. Only the standard library is used.

  python tools/fetch_stops.py            fill what is still empty
  python tools/fetch_stops.py --all      fetch everything again
  python tools/fetch_stops.py --text     summaries, credits and picture addresses only, without downloading pictures
  python tools/build_stops.py            then copy the result into the map
"""
import glob, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

AGENT = "peta-integrasi-jabodetabek/1.0 (https://github.com/bayazidbh/peta-integrasi-jabodetabek)"
WIDTH = 960


def get(url):
    """Download; when the server asks to slow down, wait as long as it says."""
    for _ in range(15):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            if b"robot policy" in e.read():  # a refusal, not a queue: do not insist
                sys.exit("Wikimedia refuses these downloads from this connection (https://w.wiki/4wJS). Stop here and try another day.")
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(300, int(wait) if wait.isdigit() else 60) + 2)
    raise RuntimeError("the server keeps asking to slow down: " + url)


def api(site, titles, size, **q):
    """{asked title: page}, many titles per call; follows redirects."""
    out = {}
    for i in range(0, len(titles), size):
        part = titles[i:i + size]
        r = json.loads(get("https://%s/w/api.php?%s" % (site, urllib.parse.urlencode(dict(
            q, action="query", format="json", formatversion=2, redirects=1, maxlag=5, titles="|".join(part))))))["query"]
        pages = {p["title"]: p for p in r["pages"]}
        to = {x["from"]: x["to"] for x in r.get("normalized", []) + r.get("redirects", [])}
        for t in part:
            n = t
            while n in to:
                n = to[n]
            out[t] = pages.get(n, {"missing": True})
        time.sleep(1)
    return out


def put(text, field, value):
    return re.sub(r"(?m)^(%s\s*:).*$" % re.escape(field), lambda m: (m[1] + " " + value).rstrip(), text, count=1)


def shorten(text, limit=420):
    """Whole sentences up to the limit."""
    out = ""
    for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
        if out and len(out) + len(s) > limit:
            break
        out += (" " if out else "") + s
    return out


def author(t):
    t = re.sub(r"\s*\(\s*(bicara|talk).*?\)", "", t).strip()
    return t if len(t) <= 80 else t[:77].rstrip() + "..."


def main():
    files = {}
    for path in sorted(glob.glob("assets/stops/database/*/*.txt")):
        text = open(path, encoding="utf-8").read()
        field = lambda f: (re.search(r"(?m)^%s\s*:[ \t]*(.*)$" % f, text) or [0, ""])[1].strip()
        full = text.partition("\nRingkasan:")[2].strip() and field("Gambar")
        if field("Wikipedia") and ("--all" in sys.argv or not full):
            files[path] = field("Wikipedia")
    pages = api("id.wikipedia.org", sorted(set(files.values())), 20, prop="extracts|pageimages", exintro=1, explaintext=1,
                exlimit=20, piprop="name", pilimit=50)
    names = sorted({"File:" + p["pageimage"].replace("_", " ") for p in pages.values() if p.get("pageimage")})
    pics = api("commons.wikimedia.org", names, 50, prop="imageinfo", iiprop="url|user|extmetadata", iiurlwidth=WIDTH)
    # the rest is stored on Wikipedia itself: use it only when it is marked as free media there
    rest = [n for n in names if not pics[n].get("imageinfo")]
    local = api("id.wikipedia.org", rest, 50, prop="imageinfo|categories", iiprop="url|user|extmetadata", iiurlwidth=WIDTH, cllimit=500)
    pics.update({n: p for n, p in local.items() if any("Semua media bebas" in c["title"] for c in p.get("categories", []))})
    for path, title in files.items():
        page = pages[title]
        if page.get("missing"):
            print("?", path, "no article called", title)
            continue
        mode, slug = os.path.basename(os.path.dirname(path)), os.path.basename(path)[:-4]
        head = open(path, encoding="utf-8").read().partition("\nRingkasan:")[0]
        text = put(head, "Wikipedia", page["title"]) + "\nRingkasan:\n" + shorten(page.get("extract", "")) + "\n"
        info = pics.get("File:" + page.get("pageimage", "").replace("_", " "), {}).get("imageinfo")
        if info:
            i = info[0]
            meta = lambda k: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", i["extmetadata"].get(k, {}).get("value", ""))).split())
            ext = os.path.splitext(urllib.parse.urlparse(i["thumburl"]).path)[1].lower() or ".jpg"
            for k, v in (("Kredit gambar", author(meta("Artist")) or i.get("user", "")),
                         ("Lisensi gambar", meta("LicenseShortName").replace("CC-BY-SA-", "CC BY-SA ") or "CC BY-SA 4.0"),
                         ("Halaman gambar", i["descriptionurl"]), ("Gambar online", i["thumburl"].split("?")[0])):
                text = put(text, k, v)
            open(path, "w", encoding="utf-8").write(text)
            target = "assets/stops/pictures/%s/%s%s" % (mode, slug, ext)
            if "--text" not in sys.argv and ("--all" in sys.argv or not os.path.exists(target)):
                data = get(i["thumburl"])
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "wb") as f:
                    f.write(data)
                time.sleep(2)
            if os.path.exists(target):
                text = put(text, "Gambar", "%s/%s%s" % (mode, slug, ext))
        else:
            print("-", path, "no free picture")
        open(path, "w", encoding="utf-8").write(text)
    print(len(files), "stations checked")


if __name__ == "__main__":
    main()
