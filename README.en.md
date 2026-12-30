<p align="right"><kbd>&nbsp;<a href="README.md">ID | Bahasa Indonesia</a>&nbsp;</kbd> <kbd>&nbsp;<b>EN | English</b>&nbsp;</kbd></p>

# Peta Integrasi Jabodetabek

An interactive map of trains and buses in Greater Jakarta: KRL, local trains, LRT, MRT, BRT and TransJabodetabek, together
with the lines that are planned or under construction. It includes timetables, a route planner and a page for every
operating line. The interface is in Indonesian.

**[Open the map](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

<p><img src="docs/desktop.png" alt="A route from Cibitung to Tangerang on a desktop" width="57%"> <img src="docs/phone.png" alt="The same route on a phone" width="17%"> <img src="docs/phone-line.png" alt="The KRL Tangerang line page on a phone" width="17%"></p>

## Features

**Routes**

- Finds routes that combine trains and buses, including transfers and walking
- Plans from a departure time (**Berangkat**) or an arrival time (**Sampai**)
- Lets you build a route yourself: pick a vehicle, where to get off, then the connection
- Warns about tight transfers and offers the next departure
- Allows more time for buses on weekday peaks
- Undo and redo for every change to a route

**Lines and stations**

- A page for every line, with its directions, departures, stops and connecting lines
- Departures and arrivals for every station and stop
- Timetables for every operating line, also available as [text files](assets/schedule/)
- Short facts and a photo for every station, and a button to Google Maps; the data is in the [station database](assets/stops/)

**Map**

- Operating and planned lines on one map; operating lines follow the real tracks and roads
- The chosen route or line is highlighted, and the rest of the network is dimmed
- Lines use their official colours where these exist
- Satellite and road map backgrounds that get sharper as you zoom in
- Works on phones, tablets and desktops, in light and dark mode
- Can be saved as a single HTML file that works offline

## Using the map

On phones, the **Peta** (map), **Rute** (routes) and **Jalur** (lines) tabs are at the bottom of the screen. On desktops, the
**Rute** and **Jalur** buttons are next to the search bar and open a side panel.

| To do this | Do this |
|---|---|
| Find a route | Open **Rute**, then fill in **Dari** (from) and **Ke** (to) |
| Find a route from a station | Tap the station, then choose **Rute dari sini** (from here) or **Rute ke sini** (to here) |
| Set a departure or arrival time | In **Rute**, choose **Berangkat** (leave after) or **Sampai** (arrive by), then set the day and time |
| Use only trains or only buses | In **Rute**, change **Semua moda** (all modes) |
| Build a route yourself | In **Rute**, tap **Susun sendiri per kereta**, or tap a departure in the station panel |
| Undo or redo a change | Tap the curved arrows at the top right of the **Rute** page |
| See one line | Open **Jalur**, then pick or search for the line |
| See a station's timetable | Tap the station, then choose **Berangkat** (departures) or **Tiba** (arrivals) |
| See facts and a photo of a station | Tap the station, then tap **(i)** |
| Open the location in Google Maps | Tap the station or stop, then tap the pin |
| Check another day or time | Tap the button with the clock |
| Find a station or stop | Type its name in the search bar |
| Show or hide a mode | Tap **KRL**, **LRT**, **MRT** or **BRT** |
| Show planned lines of the selected modes | Turn on **Rencana** |
| Switch to a ready-made view | Tap **Preset** |
| Choose individual lines or the background | Tap **Layer** |
| Move and zoom | Drag; pinch, scroll or double-tap; or use the + and − buttons |
| Return to the Greater Jakarta view | Tap the frame button below − |
| Refresh on a phone | Move the map to its northern edge, pull down, then release |
| Bring the address bar back on Android | Zoom out again when the map is already at its widest, or tap the frame button below − |
| Save an offline copy | **Layer** > **Simpan untuk offline** |

Keyboard: `/` search, `+` `-` zoom, `0` reset, arrow keys to move, `Esc` to close, `Ctrl+Z` and `Ctrl+Y` to undo and redo
route changes.

## About the timetables and estimates

- **Not real-time.** Check the operator's app before you travel.
- **Buses:** times marked ± are estimated from service intervals, not a fixed timetable.
- **TransJabodetabek:** running times on toll roads are recalculated, because the source data makes them far too long. The results
  were checked against reported times for B51, D41, P11 and T31.
- **Tight transfers:** transfers under 5 minutes are marked ⚠️, as are those where walking takes up nearly all the time.
- **Walking:** estimated from the straight-line distance between stations, so the real time may differ.
- **Peak hours:** on weekdays at 06.00–09.00 and 16.00–20.00, buses are assumed to run up to 20% late on busways and 50% late
  for TransJabodetabek. These margins are assumptions, not traffic data.
- **Planned lines:** drawn dashed, with approximate alignments. Their stops can be picked in **Rute** only while **Rencana** is
  on, and they have no timetable yet.

## Credits

Timetables

- KRL and airport train: [RiHuuang/JadwalKereta](https://github.com/RiHuuang/JadwalKereta) (GAPEKA 2026)
- Merak, Walahar and Jatiluhur: GAPEKA 2026 tables on [168railway](https://168railway.com/gapeka-2026/krl)
- KA Pangrango: [BTHunter](https://bthunter.live/jadwal-kereta/pangrango) (GAPEKA 2026)
- LRT Jakarta: [ModaHub](https://modahub.petakpeta.com/rute/lrtj/LRT_JAKARTA/kelapa-gading-manggarai)
- MRT: [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d), © 2026 Rifqi Fadhlurrakhman, MIT License
- LRT Jabodebek: [gtfs-lrt-jabodebek](https://github.com/MuhammadNafishZaldinanda/gtfs-lrt-jabodebek), © 2026 Muhammad Nafish Zaldinanda, MIT License
- Transjakarta: GTFS copy from [darren7753/Jakarta-Public-Transport-Dashboard](https://github.com/darren7753/Jakarta-Public-Transport-Dashboard)
- Service intervals of B25, B51, D41 and S61 follow news reports from when the routes were launched

Station details

- Position, code, address and elevation: © OpenStreetMap contributors (ODbL), from a copy in
  [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d)
- Summaries: Indonesian Wikipedia, CC BY-SA 4.0
- Photos: Wikimedia Commons; the photographer and licence are shown under each photo

Line colours

- KRL, MRT and LRT: the DKI Jakarta wayfinding guideline (Governor's Decree 31/2022), as transcribed in
  [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d)
- Buses: Transjakarta GTFS
- Airport train, Merak, Walahar, Jatiluhur, Pangrango and planned MRT lines other than North–South: our own choice

Maps

- Roads, tracks and places: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL, via [Geofabrik](https://download.geofabrik.de)
- Satellite images: [EOxCloudless](https://cloudless.eox.at) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- Most detailed satellite level: Esri World Imagery, streamed from Esri
- Simplified fallback map: [Natural Earth](https://www.naturalearthdata.com)

## Licence

The source code is © 2026 Bayazid B. Halim, licensed under the [GNU GPL v3.0 or later](LICENSE).
Map and timetable data are not covered by it and keep the licences of their sources above.
