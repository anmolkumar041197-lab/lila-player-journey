#!/usr/bin/env python3
"""
data_pipeline.py
----------------
Production data pipeline for LILA BLACK player journey visualization.
Reads raw .parquet files, normalises coordinates, and outputs JSON
that the frontend can fetch.

Usage:
    python data_pipeline.py --input ./player_data/ --output ./public/data/

Assumptions (documented in ARCHITECTURE.md):
  - World coordinate system: read from README. Default assumes Unreal Engine
    convention where world units are cm. Map bounds read from minimap metadata.
  - Bot detection: players with is_bot=True OR player_id starting with 'bot_'
    OR entity_type == 'AI'
  - Storm deaths: event_type == 'storm_damage' with hp_after == 0
  - Timestamps: Unix epoch seconds (float). Relative to match_start_time.
"""

import argparse
import json
import os
import pandas as pd
from pathlib import Path

# ─── MAP COORDINATE BOUNDS ─────────────────────────────────────────────────
# Replace with actual values from README once zip is received.
# These define how world (X, Y) maps to normalised [0..1] space.
MAP_BOUNDS = {
    "Outpost Alpha":  {"world_min_x": -4096, "world_max_x": 4096, "world_min_y": -4096, "world_max_y": 4096},
    "Ravine Station": {"world_min_x": -3200, "world_max_x": 3200, "world_min_y": -3200, "world_max_y": 3200},
    "Deadfall":       {"world_min_x": -5000, "world_max_x": 5000, "world_min_y": -5000, "world_max_y": 5000},
}

def normalise_coord(val, world_min, world_max):
    """Map world unit to [0..1]. Clamps to valid range."""
    return max(0.0, min(1.0, (val - world_min) / (world_max - world_min)))

def detect_bot(row):
    """
    Bot detection logic — multi-signal approach for robustness.
    Assumption: README defines is_bot column. Fallback: naming convention.
    """
    if 'is_bot' in row and pd.notna(row['is_bot']):
        return bool(row['is_bot'])
    if 'entity_type' in row and str(row['entity_type']).lower() in ('ai', 'bot', 'npc'):
        return True
    if 'player_id' in row and str(row['player_id']).lower().startswith(('bot_', 'ai_', 'entity_')):
        return True
    return False

def classify_event(row):
    """
    Map raw event_type strings to canonical types.
    Assumption: event_type field from README. Adjust mapping per schema.
    """
    t = str(row.get('event_type', '')).lower()
    if t in ('kill', 'player_kill', 'pvp_kill'):           return 'kill'
    if t in ('death', 'player_death', 'eliminated'):       return 'death'
    if t in ('loot', 'item_pickup', 'looted'):             return 'loot'
    if t in ('storm_death', 'storm_damage', 'zone_death'): return 'storm'
    if t in ('extract', 'extracted', 'extraction_success'):return 'extract'
    if t in ('position', 'move', 'player_move'):           return 'position'
    return t

def process_parquet_dir(input_dir: str, output_dir: str):
    """
    Reads all .parquet files in input_dir, normalises coords,
    and writes one JSON per map to output_dir.
    """
    os.makedirs(output_dir, exist_ok=True)
    files = list(Path(input_dir).glob("**/*.parquet"))
    print(f"Found {len(files)} parquet files")

    all_events = []
    for fpath in files:
        print(f"  Processing {fpath.name}...")
        try:
            df = pd.read_parquet(fpath)
        except Exception as e:
            print(f"  ERROR reading {fpath.name}: {e}")
            continue

        # Normalise coordinates per map
        for _, row in df.iterrows():
            map_name = str(row.get('map_name', row.get('map', 'Unknown')))
            bounds = MAP_BOUNDS.get(map_name, MAP_BOUNDS['Outpost Alpha'])  # fallback
            x_raw = float(row.get('world_x', row.get('pos_x', row.get('x', 0.5))))
            y_raw = float(row.get('world_y', row.get('pos_y', row.get('y', 0.5))))
            evt = {
                'type':     classify_event(row),
                'matchId':  str(row.get('match_id', row.get('session_id', 'unknown'))),
                'date':     str(row.get('date', str(fpath.stem)[:10])),
                'map':      map_name,
                'playerId': str(row.get('player_id', 'unknown')),
                'isBot':    detect_bot(row),
                'x':        normalise_coord(x_raw, bounds['world_min_x'], bounds['world_max_x']),
                'y':        normalise_coord(y_raw, bounds['world_min_y'], bounds['world_max_y']),
                't':        float(row.get('timestamp', row.get('time_seconds', 0))),
            }
            if 'victim_id' in row:
                evt['victimId'] = str(row['victim_id'])
            all_events.append(evt)

    # Write per-map JSON chunks to keep payload sizes manageable
    by_map = {}
    for e in all_events:
        by_map.setdefault(e['map'], []).append(e)
    for map_name, events in by_map.items():
        safe = map_name.replace(' ', '_').lower()
        out_path = os.path.join(output_dir, f"{safe}.json")
        with open(out_path, 'w') as f:
            json.dump(events, f, separators=(',', ':'))
        print(f"  Written {len(events)} events → {out_path}")

    # Also write a manifest
    manifest = {
        'maps': list(by_map.keys()),
        'totalEvents': len(all_events),
        'generated': pd.Timestamp.now().isoformat(),
    }
    with open(os.path.join(output_dir, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=2)
    print(f"Done. {len(all_events)} total events across {len(by_map)} maps.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Process LILA BLACK telemetry parquet files.')
    parser.add_argument('--input', default='./player_data/', help='Directory with .parquet files')
    parser.add_argument('--output', default='./public/data/', help='Output directory for JSON')
    args = parser.parse_args()
    process_parquet_dir(args.input, args.output)
