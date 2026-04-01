# LILA BLACK — Player Journey Visualization Tool

A browser-based tool for Level Designers to explore player behavior on LILA BLACK's maps.
Built as part of the LILA Games APM Written Test.

**Live demo:** `https://lila-journey-viz.vercel.app` *(deploy from this repo — see setup below)*

---

## Features

| Feature | Status |
|---|---|
| Player path visualization on minimap | ✅ |
| Human vs bot visual distinction | ✅ |
| Kill, death, loot, storm death event markers | ✅ |
| Filter by map / date / match / player type | ✅ |
| Timeline playback with speed control | ✅ |
| Heatmap overlays (kill zones, death zones, traffic) | ✅ |
| Zoom + pan on map | ✅ |
| Hover tooltip on events | ✅ |
| Zone hotness ranking | ✅ |
| Match stats summary | ✅ |

---

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| Frontend | Vanilla HTML + Canvas 2D | Zero dependencies, instant load, works in any browser |
| Data pipeline | Python 3 + pandas | Reads parquet, normalises coordinates, outputs JSON |
| Hosting | Vercel / Netlify (static) | Free, one-click deploy, shareable URL |

Full architecture rationale: see [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## Setup

### Quick start (demo mode — synthetic data)
```bash
# Just open in browser — no server needed
open public/index.html
# Or serve locally:
python3 -m http.server 8080 --directory public/
# Then visit: http://localhost:8080
```

### With real parquet data
```bash
# 1. Install Python dependencies
pip install pandas pyarrow

# 2. Process the parquet files
python data_pipeline.py \
  --input ./player_data/ \
  --output ./public/data/

# 3. In index.html, replace the generateSyntheticData() call in init() with:
#    const resp = await fetch('/data/manifest.json');
#    const manifest = await resp.json();
#    for (const mapName of manifest.maps) {
#      const r2 = await fetch('/data/' + mapName.replace(/ /g,'_').toLowerCase() + '.json');
#      S.rawEvents.push(...await r2.json());
#    }

# 4. Serve and open
python3 -m http.server 8080 --directory public/
```

### Deploy to Vercel
```bash
npm install -g vercel
vercel --prod public/
```

---

## Environment variables

None required. The tool is fully client-side.

---

## Repository structure

```
├── public/
│   ├── index.html          # Single-file frontend application
│   ├── data/               # Generated JSON (after running pipeline)
│   │   ├── manifest.json
│   │   ├── outpost_alpha.json
│   │   └── ...
│   └── minimap_*.png       # Minimap images (from player_data.zip)
├── data_pipeline.py        # Parquet → JSON conversion script
├── ARCHITECTURE.md         # System design doc
├── INSIGHTS.md             # Three data-driven level design insights
└── README.md               # This file
```

---

## Coordinate system

See [ARCHITECTURE.md](./ARCHITECTURE.md#coordinate-mapping--the-tricky-part) for the full walkthrough.
Short version: world units → normalised [0..1] → canvas pixels via `worldToCanvas()`.
Y-axis flip applied if Unreal's Y-up convention is used in the data.

---

## Assumptions

Documented in full in [ARCHITECTURE.md](./ARCHITECTURE.md#assumptions-made-where-data-was-ambiguous).
Key ones:
- Bot detection: `is_bot` column → `entity_type == 'AI'` → player_id prefix (multi-signal fallback)
- Timestamps: Unix epoch seconds relative to match start
- Map bounds: configured in `MAP_CONFIGS` in `index.html` and `MAP_BOUNDS` in `data_pipeline.py`

---

## Insights

Three data-driven level design insights from the visualization: [INSIGHTS.md](./INSIGHTS.md)

---

*Built by Anmol Kumar for LILA Games APM Written Test*
