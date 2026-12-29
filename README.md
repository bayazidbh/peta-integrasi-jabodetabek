# Peta Integrasi Jabodetabek

An interactive map of trains and buses in Greater Jakarta: KRL, local trains, LRT, MRT, BRT and TransJabodetabek,
together with the lines that are planned or under construction. The interface is in Indonesian.

**[Open the map](https://bayazidbh.github.io/peta-integrasi-jabodetabek/)**

<p><img src="docs/desktop.png" alt="A route from Cibitung to Tangerang on a desktop" width="72%"> <img src="docs/phone.png" alt="The same route on a phone" width="22%"></p>

## Features

- Operating and planned lines on one map; operating rail lines follow the real tracks
- Next departures and arrivals for each station, with the stops and times of every trip
- Timetables for every operating line, also available as [text files](schedule/)
- Route planner with transfers across trains and buses, or a trip built one vehicle at a time
- Warnings for tight transfers, and wider arrival estimates for buses on weekday peaks
- A page for every line, with its stops, transfers and departures; the chosen line or route stands out on the map
- Station and stop finder
- Satellite and road map backgrounds that get sharper as you zoom in
- Works on phones, tablets and desktops, in light and dark mode
- Can be saved as a single HTML file that works offline

## Using the map

| To do this | Do this |
|---|---|
| Move and zoom | Drag; pinch, scroll or double-tap; or use the + and − buttons |
| Return to the Greater Jakarta view | Tap the frame button below − |
| Find a station or stop | Type its name in the search bar |
| See a timetable | Tap a station, then choose **Berangkat** (departures) or **Tiba** (arrivals) |
| Plan a trip | Open **Rute**, then fill in the origin and destination |
| Plan by departure or arrival time | In **Rute**, choose **Berangkat** (leave after) or **Sampai** (arrive by), then set the day and time |
| Build a trip yourself | In **Rute**, tap **Susun sendiri per kereta**, or tap a departure in the station panel |
| Browse the lines | Open **Jalur** |
| Check another day or time | Tap the button with the clock |
| Show or hide a mode | Tap **KRL**, **LRT**, **MRT** or **BRT** |
| Show planned lines of the selected modes | Tap **Rencana** |
| Switch to a ready-made view | Tap **Preset** |
| Choose individual lines or the background | Tap **Layer** |
| Save an offline copy | **Layer** > **Simpan untuk offline** |

Keyboard: `/` search, `+` `-` zoom, `0` reset, arrow keys to move, `Esc` to close, `Ctrl+Z` and `Ctrl+Y` to undo and redo route changes.

Dashed lines are planned or under construction, and their alignments are approximate. Timetables are not real-time;
bus times, marked ±, are estimated from service intervals. A transfer is marked as tight when it is under 5 minutes. On weekday
peaks (06.00–09.00 and 16.00–20.00) the planner allows for buses running late: up to 20% on busways and 50% for TransJabodetabek.
These margins are assumptions, not traffic data. Check the operator's app before you travel.

## Credits

Timetables

- KRL and airport train: [RiHuuang/JadwalKereta](https://github.com/RiHuuang/JadwalKereta) (GAPEKA 2026)
- Merak, Walahar and Jatiluhur: GAPEKA 2026 tables on [168railway](https://168railway.com/gapeka-2026/krl)
- KA Pangrango: [BTHunter](https://bthunter.live/jadwal-kereta/pangrango) (GAPEKA 2026)
- LRT Jakarta: [ModaHub](https://modahub.petakpeta.com/rute/lrtj/LRT_JAKARTA/kelapa-gading-manggarai)
- MRT: [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d), © 2026 Rifqi Fadhlurrakhman, MIT License
- LRT Jabodebek: [gtfs-lrt-jabodebek](https://github.com/MuhammadNafishZaldinanda/gtfs-lrt-jabodebek), © 2026 Muhammad Nafish Zaldinanda, MIT License
- Transjakarta: GTFS copy from [darren7753/Jakarta-Public-Transport-Dashboard](https://github.com/darren7753/Jakarta-Public-Transport-Dashboard)

Line colours

- Rail: the DKI Jakarta wayfinding guideline (Governor's Decree 31/2022), as transcribed in [rifqifdr/jakarta-transit-3d](https://github.com/rifqifdr/jakarta-transit-3d); airport, Merak, Walahar, Jatiluhur, Pangrango and planned lines are our own choice
- Bus: Transjakarta GTFS

Maps

- Roads, tracks and places: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL, via [Geofabrik](https://download.geofabrik.de)
- Satellite images: [EOxCloudless](https://cloudless.eox.at) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- Most detailed satellite level: Esri World Imagery, streamed from Esri
- Simplified fallback map: [Natural Earth](https://www.naturalearthdata.com)

## Licence

The source code is © 2026 Bayazid B. Halim, licensed under the [GNU GPL v3.0 or later](LICENSE).
Map and timetable data are not covered by it and keep the licences of their sources above.
