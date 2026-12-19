# Orbital Network Atlas: Santa Edition

A seasonal edition of the [Orbital Network Atlas](https://github.com/bobroberts2639/Pangolin-Orbital-Network-Atlas-datamap-with-pwa),
the live 3D atlas of **satellite-to-ground-station data links**. Everything in the main atlas is
here: 13,000+ networking satellites positioned from today's orbital elements, 5,000+ ground
sites, the similarity map, coverage heatmap and build-out timeline. This edition adds a
**Santa tracker** for December.

**Open it:** https://bobroberts2639.github.io/Pangolin-Orbital-Network-Atlas-datamap-with-pwa-santa/

<img src="qr/orbital-network-atlas-santa-qr.png" alt="QR code linking to the Orbital Network Atlas: Santa Edition" width="220">

![Santa's sleigh over the globe with the tracker card open](docs/screenshot.png)

## Santa tracker

Press **Santa** in the top bar (or `s`). The button shows from 1 December to 6 January and
glows while the real flight is under way. During the flight the tracker opens by itself on
the first visit of a browser session; add `?santa` to the address to open it any time.

- **The flight:** Santa leaves the North Pole at **09:00 UTC on 24 December** (1 am Pacific) and
  reaches every stop between **local midnight and 1 am** on Christmas morning, one time zone at a
  time from Kiribati (UTC+14) to American Samoa (UTC-11). He is home by **13:00 UTC on 25 December**
  (5 am Pacific): 28 hours, 277 stops in 32 time zones, about 376,000 km.
- **On the globe:** an original illustration of Santa, his sleigh and eight reindeer in four pairs, banking
  as he turns, with a sparkle trail behind him and light **snowfall**: the **Snow** button beside Santa (or `n`)
  switches it on and off.
- **Click the sleigh** to follow it with the camera and open the tracker card: last and next
  stop, arrival time in your own time zone, distance flown, speed, and a playful gifts counter.
  Dragging the globe hands the camera back to you; *Follow sleigh* picks him up again. While you follow
  him the satellites dim to 40% so the sleigh stands out.
- **Relaying via:** candy-cane beams link the sleigh to the networking satellites above him
  and to the nearest ground station, both listed in the card. Santa is online too.
- **Links out:** the Wikipedia page for the town he is visiting, and the **official NORAD Tracks
  Santa** tracker.
- **Before the 24th:** the sleigh waits at the North Pole with a countdown. *Preview flight*
  runs the whole night on the sim clock at 600× (under 3 minutes); press **NOW** to come back.
- **Similarity map:** the sleigh rides beside whichever ground network is nearest to him.
- **Christmas banner:** on 24 and 25 December (in each visitor's own calendar) a *Merry Christmas
  Eve!* / *Merry Christmas!* banner says where Santa is, with a button to follow him. It shrinks to one
  line on phones while the tracker card is open, and stays closed once dismissed. Preview it with
  `?xmas=24` or `?xmas=25`.
- **Search:** typing *Santa* (or sleigh, reindeer, Christmas…) offers the tracker, and typing a
  town on his route shows when he arrives there in your time. Enter or a tap opens the tracker.

**Hats off to the originals:** NORAD Tracks Santa, which has answered the call every Christmas
Eve since 1955, and Google Santa Tracker. This edition is an independent, just-for-fun tribute
and is not affiliated with either.

The route is built by `pipeline/santa_route.py` from GeoNames cities (capitals first, then cities
over 570,000 people, thinned to one per 490 km, plus some remote and polar favourites). Times are stored
relative to 24 December, so the same `data/santa.json` works every year. The gifts counter is a
festive estimate shared out by population.

## What you can do

- **Globe:** satellites move in real time, or at 60× or 600× speed. Links are drawn from each
  online ground site to the satellites above its elevation mask. Country borders stay
  readable at full-globe zoom.
- **Click a satellite** to open its **CelesTrak** catalogue record. Ground sites open their
  **FCC filing**, or their source page if they have none. Shift-click selects without
  opening anything.
- **Selecting a satellite** draws its orbit, its ground track (one orbit back and one
  forward) and its 25° visibility footprint. The inspector lists its live links.
- **Coverage heatmap** (`h`): shades each point on Earth by how many of the shown satellites
  are above 25° elevation there right now. Hover the globe for the exact count.
- **Motion trails** (`t`), a modelled **Starlink laser mesh**, and a **true-scale altitude**
  option.
- **Similarity map:** every satellite and ground site laid out with UMAP and clustered with
  HDBSCAN, with hand-written labels at three zoom levels.
- **Filters:** constellation, ground-segment type, launch or commissioning year, altitude,
  orbit class and status. There are also filters for sites with FCC filings and sites
  operating under temporary authority.
- **Build-out timeline:** play it to watch the constellations and the ground network grow.

Touch: one finger rotates or pans, two fingers pinch to zoom; the `+`/`−` buttons also zoom.

Keys: `s` Santa · `1` globe · `2` similarity · `3` both · `/` search · `k` pause clock · `l` links ·
`h` heatmap · `t` trails · `n` snow · `space` build-out · `+`/`-` zoom · `r` reset.

## Install as an app

The site is a PWA with a web manifest, a service worker and icons.

- **Desktop Chrome or Edge:** use the **Install** button in the top bar, or the install icon
  in the address bar.
- **Android:** use the browser menu, then **Install app**.
- **iPhone or iPad:** in Safari, tap **Share**, then **Add to Home Screen**.

The app shell, textures and data are cached on first load. `data/orbital.json` is fetched
network-first, so each day's refresh shows up and the last copy is used when offline.

## Repository layout

| Path | What it is |
|---|---|
| `index.html` | The whole app (three.js globe + canvas similarity map). No build step. |
| `manifest.webmanifest`, `sw.js`, `icons/` | PWA manifest, service worker, icon set (normal + maskable) |
| `data/orbital.json` | Satellites, ground sites, similarity layout and labels (about 4 MB) |
| `data/borders.json` | Country outlines for the globe |
| `data/santa.json`, `assets/santa-sleigh.svg` | Santa's route and sleigh artwork |
| `data/fcc/` | The FCC filing list, tagged, plus the raw temporary-authority pull |
| `assets/` | Earth textures and `three.min.js` (served locally so the app works offline) |
| `pipeline/` | Rebuild scripts plus every input they need |
| `notebooks/orbital_network_atlas.ipynb` | Narrated write-up of how the atlas was built, with figures (section 12: Santa's route) |
| `qr/` | QR code to this edition (PNG + SVG) |
| `docs/og-image.png` | Link-preview card shown when the address is shared |
| `DATA.md` | Provenance, method, validation numbers and known gaps. **Read before publishing.** |
| `.github/workflows/refresh.yml` | Daily orbit refresh (GitHub Action) |

## Hosting on GitHub Pages

1. Push this repository to `main`.
2. In the repository **Settings**, open **Pages**. Under **Build and deployment**, choose
   **Deploy from a branch**, then `main` and `/ (root)`.
3. The app is served at the URL above within a minute or two. `.nojekyll` is included so
   every file is served as-is.
4. In **Settings**, open **Actions**, then **General**. Allow **Read and write permissions**
   for workflows, so the daily refresh can commit.

## Daily refresh

`.github/workflows/refresh.yml` runs every day at 11:48 UTC. You can also run it from
**Actions**: open **Daily orbit refresh** and click **Run workflow**. Each run:

1. Downloads fresh CelesTrak elements and the SATCAT catalogue (via GitHub mirrors), plus
   the Starlink PoP list.
2. Rebuilds the master table.
3. Re-fits every orbit with SGP4 to the current hour.
4. Commits `data/orbital.json` if it changed.

It refuses to commit a payload with fewer than 10,000 satellites or 4,000 stations.
Satellites launched since the similarity layout was computed are placed next to their
nearest neighbours in feature space.

Run it locally:

```bash
cd pipeline
pip install numpy sgp4
python refresh.py          # writes out/orbital.json
cp out/orbital.json ../data/orbital.json
```

Serve locally with `python -m http.server 8000` from the repository root. Browsers block
`fetch` on `file://`, so opening `index.html` directly won't load the data.

## Accuracy, briefly

- **Satellite positions:** median about 10 km against full SGP4 at the refresh time. The
  error grows over the following days.
- **Beams:** a geometric model of which satellites each site can see, not observed traffic.
- **Ground-site locations:** most are exact. Some are town-level or reported only. The
  inspector says which basis each site uses.

The details are in `DATA.md`.

## Sources and credits

- **Orbital elements and catalogue:** CelesTrak (Dr T.S. Kelso), via GitHub mirrors
  `satvisorcom/satvisor-data` and `2048lr/celestrak-mirror`.
- **SatNOGS ground stations:** Libre Space Foundation (ODbL).
- **Starlink PoPs and community gateways:** `clarkzjw/starlink-geoip-data` (University of
  Victoria).
- **Starlink gateway list:** starlinkinsider.com (compiled from FCC filings).
- **FCC Form 312 Schedule B data:** FCC ICFS, a US public record.
- **Earth imagery:** NASA Blue Marble and Black Marble.
- **Country borders:** `johan/world.geo.json`.
- **Santa artwork:** original illustration made for this edition.
- **Geocoding:** GeoNames (CC-BY 4.0).
- **3D rendering:** three.js (MIT).
