#!/usr/bin/env python3
# Copyright (C) 2026 Bayazid B. Halim
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Fill the empty Google place IDs in assets/stops/google-maps.txt, so the pin button opens the exact station or stop.
Needs a Google Maps Platform key with "Places API (New)" turned on. Only IDs are requested (Text Search, IDs Only).

  GOOGLE_MAPS_API_KEY=... python tools/fetch_places.py
  python tools/build_stops.py            then copy the result into the map
"""
import json, os, sys, time, urllib.error, urllib.request

FILE = "assets/stops/google-maps.txt"
NAME = {"KRL": "Stasiun %s", "LRT": "Stasiun LRT %s", "MRT": "Stasiun MRT %s", "BRT": "Halte bus %s"}


def find(key, text, lat, lon, meters):
    """ID of the best match inside a square around the stop, or None."""
    a, b = meters / 111320, meters / 110600
    body = {"textQuery": text, "languageCode": "id", "pageSize": 1, "locationRestriction": {"rectangle": {
        "low": {"latitude": lat - a, "longitude": lon - b}, "high": {"latitude": lat + a, "longitude": lon + b}}}}
    r = urllib.request.Request("https://places.googleapis.com/v1/places:searchText", json.dumps(body).encode(), {
        "Content-Type": "application/json", "X-Goog-Api-Key": key, "X-Goog-FieldMask": "places.id"})
    try:
        found = json.load(urllib.request.urlopen(r, timeout=30)).get("places")
    except urllib.error.HTTPError as e:
        sys.exit("Google refused the request (%s): %s" % (e.code, e.read().decode()[:400]))
    return found[0]["id"] if found else None


def main():
    key = os.environ.get("GOOGLE_MAPS_API_KEY") or sys.exit(__doc__)
    lines, new, none = open(FILE, encoding="utf-8").read().splitlines(), 0, 0
    try:
        for i, line in enumerate(lines):
            c = [x.strip() for x in line.split("|")]
            if len(c) != 4 or c[0] not in NAME or c[3]:
                continue
            lat, lon = map(float, c[2].split(","))
            c[3] = find(key, NAME[c[0]] % c[1], lat, lon, 150 if c[0] == "BRT" else 350) or ""
            new, none = new + bool(c[3]), none + (not c[3])
            lines[i] = " | ".join(c).rstrip()
            time.sleep(.1)
    finally:  # keep what was found, also after an error
        open(FILE, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(new, "IDs added,", none, "not found")


if __name__ == "__main__":
    main()
