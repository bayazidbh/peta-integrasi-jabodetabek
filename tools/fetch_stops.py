#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Fill the station database from Indonesian Wikipedia: a short summary and one freely licensed picture per station.
Needs internet access to id.wikipedia.org, commons.wikimedia.org and upload.wikimedia.org. Only the standard library is used.

  python tools/fetch_stops.py            fill what is still empty
  python tools/fetch_stops.py --all      fetch everything again
  python tools/build_stops.py            then copy the result into the map
"""
import glob, html, json, os, re, sys, time, urllib.parse, urllib.request

AGENT = "peta-integrasi-jabodetabek/1.0 (https://github.com/bayazidbh/peta-integrasi-jabodetabek)"
WIDTH = 960


def get(url):
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
    raise RuntimeError("too many requests: " + url)


def api(site, **q):
    q.update(action="query", format="json", formatversion=2, redirects=1)
    return json.loads(get("https://%s/w/api.php?%s" % (site, urllib.parse.urlencode(q))))["query"]["pages"][0]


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


def main():
    done = 0
    for path in sorted(glob.glob("assets/stops/database/*/*.txt")):
        text = open(path, encoding="utf-8").read()
        value = lambda f: (re.search(r"(?m)^%s\s*:[ \t]*(.*)$" % f, text) or [0, ""])[1].strip()
        title, mode, slug = value("Wikipedia"), os.path.basename(os.path.dirname(path)), os.path.basename(path)[:-4]
        head, _, summary = text.partition("\nRingkasan:")
        if not title or ("--all" not in sys.argv and summary.strip() and value("Gambar")):
            continue
        try:
            page = api("id.wikipedia.org", titles=title, prop="extracts|pageimages", exintro=1, explaintext=1, piprop="name")
        except Exception as e:
            print("!", path, e)
            continue
        if page.get("missing"):
            print("?", path, "no article called", title)
            continue
        text = put(head, "Wikipedia", page["title"]) + "\nRingkasan:\n" + shorten(page.get("extract", "")) + "\n"
        name = page.get("pageimage")
        if name:
            pic = api("commons.wikimedia.org", titles="File:" + name, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=WIDTH)
            if not pic.get("missing") and pic.get("imageinfo"):  # not on Commons means it is not freely licensed
                i = pic["imageinfo"][0]
                meta = lambda k: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", i["extmetadata"].get(k, {}).get("value", ""))).split())
                ext = os.path.splitext(urllib.parse.urlparse(i["thumburl"]).path)[1].lower() or ".jpg"
                os.makedirs("assets/stops/pictures/" + mode, exist_ok=True)
                with open("assets/stops/pictures/%s/%s%s" % (mode, slug, ext), "wb") as f:
                    f.write(get(i["thumburl"]))
                for k, v in (("Gambar", "%s/%s%s" % (mode, slug, ext)), ("Kredit gambar", meta("Artist") or "tidak disebutkan"),
                             ("Lisensi gambar", meta("LicenseShortName")), ("Halaman gambar", i["descriptionurl"])):
                    text = put(text, k, v)
        open(path, "w", encoding="utf-8").write(text)
        done += 1
        print("+", path)
        time.sleep(.3)
    print(done, "files updated")


if __name__ == "__main__":
    main()
