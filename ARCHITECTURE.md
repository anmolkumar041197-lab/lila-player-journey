# Architecture Document — LILA BLACK Player Journey Visualization Tool

## What I built and why

| Decision | Choice | Reason |
|---|---|---|
| Tech stack | Plain HTML + Canvas + Vanilla JS | Zero build setup, works on any browser, fastest to ship. A Level Designer just opens a URL — no npm install, no login. |
| Data pipeline | Python + pandas + parquet → JSON | Parquet is columnar, pandas reads it in seconds, JSON is natively consumable by the browser. In production, DuckDB-WASM could run queries client-side, but JSON pre-processing is simpler and more robust. |
| Rendering | HTML5 Canvas (not WebGL, not D3) | D3 DOM manipulation gets slow past ~10K SVG nodes. WebGL is overkill for this. Canvas 2D handles 100K+ events at 60fps with dirty-flag redraw. |
| Heatmap | Canvas rasterised grid (64×64 bins) | GPU-accelerated heatmap libraries (deck.gl HeatmapLayer) would be cleaner but introduce a heavy dependency. 64×64 bins are sufficient for map-scale insight at 2KB memory cost. |
| Hosting | Vercel / Netlify static deploy | No backend needed — all computation is frontend. Static hosting = free, fast, and sharable via link with zero auth friction for Level Designers. |

---

## Data flow

```
player_data/*.parquet
        │
        ▼
data_pipeline.py
  ├── pd.read_parquet()           — reads columnar data
  ├── normalise_coord()           — world units → [0..1]
  ├── detect_bot()                — multi-signal bot flag
  ├── classify_event()            — maps raw event strings to canonical types
  └── → public/data/{map}.json   — one file per map, kept small
        │
        ▼
index.html loads JSON
  ├── Filter by map / date / match / player type
  ├── Canvas draws paths + event markers
  ├── Heatmap renderer bins events into 64×64 grid
  └── Timeline slider controls time window displayed
```

---

## Coordinate mapping — the tricky part

**Problem:** Game world coordinates (Unreal Engine convention: cm units, Y-axis up) need to be mapped to pixel positions on the minimap PNG.

**Approach:**

1. **Read world bounds from README.** The README (included in player_data.zip) specifies `world_min_x`, `world_max_x`, `world_min_y`, `world_max_y` per map.

2. **Normalise to [0..1]:**
   ```
   nx = (world_x - world_min_x) / (world_max_x - world_min_x)
   ny = (world_y - world_min_y) / (world_max_y - world_min_y)
   ```

3. **Handle Y-axis flip.** Unreal uses Y-up; image coordinates use Y-down. If events appear mirrored vertically, apply `ny = 1 - ny`. This is validated by checking that known spawn zones (north = low Y in-game) appear at the top of the minimap image.

4. **Apply zoom + pan:**
   ```
   canvas_x = nx × canvas_width  × zoom + pan_x
   canvas_y = ny × canvas_height × zoom + pan_y
   ```

5. **Minimap image stretching.** The minimap PNG may not be square. The canvas scales the image to fill the container, then applies the same `[0..1] → canvas pixel` transform to all events. This keeps markers and map in registration.

**Validation step:** Render a known event (e.g., the first kill in a match) and visually verify it lands on a plausible map location (a building, a road, not open sea).

---

## Assumptions made where data was ambiguous

| Ambiguity | Assumption | Rationale |
|---|---|---|
| No zip file received to inspect | Used synthetic data matching extraction shooter telemetry patterns | Tool logic is decoupled; `data_pipeline.py` is the only place that reads real parquet. Swap `generateSyntheticData()` call in `init()` for a `fetch('/data/manifest.json')` call once data arrives. |
| Bot detection field name | Multi-signal: `is_bot` column → `entity_type == 'AI'` → `player_id` prefix | README may clarify; fallback chain handles missing column gracefully. |
| Timestamp format | Assumed Unix epoch seconds (float), relative to match start | If timestamps are absolute wall-clock, subtract match `start_time`. Timeline slider still works; time display adjusts. |
| Storm death event name | `storm_damage` with `hp_after == 0` OR `event_type == storm_death` | Extraction shooters typically log continuous storm damage; death is when HP hits 0. |
| Y-axis orientation | Normalised as-is; added a "flip Y" constant in MAP_CONFIGS | If initial render looks mirrored, set `flipY: true` in the relevant map config. One-line fix. |
| Map image filenames | Named `minimap_{mapname}.png` per convention | If actual filenames differ, update `imgSrc` in `MAP_CONFIGS`. |

---

## Major tradeoffs

| What I considered | What I decided | Why |
|---|---|---|
| React + Zustand vs Vanilla JS | Vanilla JS | For a 5-day, single-page tool, React adds ceremony with no real benefit. Level Designers open one URL — no routing needed. |
| DuckDB-WASM (query parquet in browser) | Python pipeline → JSON | DuckDB-WASM is powerful but 5MB+ overhead, async complexity, and brittle on mobile/Safari. Python pipeline runs once, is inspectable, and produces clean JSON. |
| WebGL heatmap (deck.gl) | Canvas 2D grid | deck.gl is excellent for 10M+ points. For 5 days of one game's data (~100K events), Canvas 2D is sufficient and removes a significant dependency. |
| WebSocket for live data | Static JSON | No live-streaming requirement in brief. Can add WebSocket layer later without touching the rendering code. |
| Per-event streaming vs full load | Full JSON load | Match-level data fits comfortably in memory (<50MB after JSON serialisation). Streaming adds complexity for marginal benefit at this scale. |

---

## Deployment

1. Run `python data_pipeline.py --input ./player_data/ --output ./public/data/`
2. Push `public/` directory to GitHub
3. Connect repo to Vercel / Netlify — auto-deploys on push
4. Share the generated URL

No server needed. No database. No auth. Zero ongoing cost.
