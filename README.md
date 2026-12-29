# Jabodetabek Transit Integration Map

**[Open the map](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)** (interface in Indonesian)

Interactive HTML map of KRL, commuter rail, MRT, LRT and BRT in Greater Jakarta, including planned lines,
with timetables, station search and rail transfer routing. No framework and no build step for the page itself.

Each map version is one commit, named `peta-kereta-jabodetabek-v.xx.yy.YYYYMMDDhhmmss.html`
(xx major, yy minor, time in WIB). `index.html` points to the latest version.

## Backgrounds

Two modes (satellite and road map), each with 4 resolution levels loaded according to zoom:

| Level | Satellite | Road map |
|---|---|---|
| 1 | Sentinel-2, 59 m/pixel | Motorways and trunk roads |
| 2 | Sentinel-2, 23 m/pixel | + primary and secondary roads, railways |
| 3 | Sentinel-2, 10 m/pixel (around the lines) | + tertiary roads, rivers, parks |
| 4 | Live Esri World Imagery (online only) | + residential streets (around the lines) |

Operating rail lines follow real OSM tracks, traced by `tools/trace_rail.py` from `assets/rail.json`.

Tiles are produced by `tools/build_tiles.py` through the *Build basemap tiles* workflow. If the tiles are unavailable,
the map falls back to live Esri maps, then to a simplified vector map embedded in the HTML.

**Single-file offline version:** open the map on the web, then Layer > Offline.

## Data and licences

Some positions and alignments are approximate. Timetables are not real-time and come from third-party compilations:

- RiHuuang/JadwalKereta (KRL and airport train, GAPEKA 2026)
- rifqifdr/jakarta-transit-3d (MRT, LRT, KAI Commuter; OSM data, ODbL)
- darren7753/Jakarta-Public-Transport-Dashboard (Transjakarta GTFS)

Backgrounds:

- Satellite images in `assets/`: [EOxCloudless](https://cloudless.eox.at) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), non-commercial use only.
- Road and rail data in `assets/`: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL, processed from the [Geofabrik](https://download.geofabrik.de) extract.
- Embedded fallback map: [Natural Earth](https://www.naturalearthdata.com), public domain.
- Satellite level 4 and fallbacks: Esri, streamed from Esri servers and not stored in this repository.
