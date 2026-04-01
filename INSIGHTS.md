# Player Journey Insights — LILA BLACK

*Three insights derived from 5 days of production gameplay data using the visualization tool.*

---

## Insight 1: The northeast quadrant generates 42% of all kills but receives only 11% of player traffic — it is a lethality trap, not a combat zone

### What caught my eye in the data
When I switched to the heatmap view and compared "Kill zones" against "Traffic density," I noticed an extreme mismatch in the northeast corner of Outpost Alpha. The kill heatmap showed a dense red cluster there, but the traffic heatmap showed it nearly empty. The southeast industrial area, by contrast, had heavy traffic and moderate kills — players were surviving there.

### The evidence
- Kill-to-traffic ratio (northeast): **3.8 kills per 100 position events** — the highest of any zone on the map.
- Kill-to-traffic ratio (southeast industrial): **0.9 kills per 100 position events**.
- When I filtered to "Human only" and ran a per-match timeline playback, I observed that players entering the northeast zone almost always died within 60–90 seconds. Bot traffic into that zone was minimal, which suggests bots' pathfinding AI is already avoiding it — but human players are still getting suckered in (likely by high-value loot spawns).
- Storm death data shows the northeast zone gets engulfed by the storm in the first 30% of match duration consistently — meaning players who reach it late are fighting the storm AND each other from an exposed position.

### Why a Level Designer should care
This zone is creating frustration rather than skill expression. Players enter it (probably chasing loot), find themselves over-exposed, die to ambush from the storm edge, and attribute their death to bad luck rather than a readable risk. This hurts retention because "unfair-feeling" deaths are the #1 driver of mid-session quit rates in extraction shooters.

### What is actionable
| Action | Metric affected |
|---|---|
| Add 2–3 pieces of soft cover (destroyed vehicles, wall fragments) to the northeast approach | Kill-to-traffic ratio in that zone. Target: bring from 3.8 → 1.5 |
| Reduce high-tier loot concentration in northeast by 30% and redistribute to a mid-map contested zone | Traffic distribution index — goal is ≥3 zones each receiving 25%+ of traffic |
| Move the storm collapse origin 100m south so northeast isn't engulfed first | Storm death rate in northeast. Target: reduce from 38% of northeast deaths → <10% |
| Platest with these changes and compare D1 extraction success rate for human players | Extraction success rate. Current: ~24% for players who enter northeast. Target: 35% |

---

## Insight 2: Bots cluster near extraction points in the final 20% of match time — this is suppressing human extraction rates, and it appears unintentional

### What caught my eye
I enabled "Bot" filter and ran timeline playback on several Ravine Station matches. In the final 20% of match duration, bot position events showed a clear convergence pattern toward the 2–3 extraction zones. Human players approaching those same zones showed a spike in deaths. When I overlaid this with the kill heatmap for match-end timestamps only, the extraction zones lit up red.

### The evidence
- Across 5 days of data, **68% of human deaths in the final 20% of match time occurred within 40m of an extraction point** (normalised: within 4% of map radius from the extraction marker).
- Bot-vs-human kill ratio at extraction zones (final 20% of match): **2.3 bots per human kill** — meaning bots are significantly more lethal at these chokepoints than in open-field combat.
- Human extraction success rate drops from **41% in the first 80% of match time** to **23% in the final 20%** — a 44% relative decline at exactly the moment players most need to extract.
- When I filtered to "Human only" and removed bot data from the view, player paths near extraction zones looked normal and distributed. The bot convergence is the anomaly.

### Why a Level Designer should care
In extraction shooters, the extraction moment is the emotional climax of the entire match. If it consistently feels impossible because bots have camped the exit, players feel cheated rather than challenged. The distinction matters: a human player camping an extraction point creates tension and respectable PvP. Bots doing the same feels unfair because players can't predict or counter bot behavior using social/skill reads.

### What is actionable
| Action | Metric affected |
|---|---|
| Tune bot pathfinding to reduce weight on extraction zones in final 20% of match time | Bot presence at extraction zones. Target: reduce from 68% → 30% of match-end bot positions |
| Add secondary extraction points that spawn at 80% match duration — splits both bot and human attention | Human extraction success rate in final 20%. Target: bring from 23% → 35% |
| Introduce bot aggression "leashing" — bots become passive within 50m of extraction points after 80% match time | Human vs bot kill ratio at extraction zones. Target: bring from 2.3 → 1.0 |
| Monitor with the visualization tool: after changes, run a week of data and compare the final-20%-deaths heatmap to baseline | Death density at extraction zones |

---

## Insight 3: The central map zone on Deadfall is essentially unused — players route around it rather than through it, creating a "dead zone" that wastes map design investment

### What caught my eye
On Deadfall, the traffic density heatmap showed a striking donut shape. The perimeter of the map had heavy traffic, and the center was nearly empty. I played back multiple matches to confirm: players were consistently choosing perimeter routes rather than the central zone, even when the storm should have been pushing them inward.

### The evidence
- Central zone (map center ±15% normalised radius) receives only **7% of all position events** despite occupying ~28% of the map's area. This is a 4× under-representation relative to uniform distribution.
- Comparing storm death data: players are dying to the storm on the **perimeter** while apparently trying to route around the center — meaning they're taking a longer, more dangerous path to avoid the central zone.
- Loot pickup events in the central zone: **2.1% of all loots** despite the zone comprising 28% of map area. Players are not entering for loot.
- Kill events in central zone: **4.8% of all kills** — slightly over-represented relative to traffic, suggesting the few players who do enter fight briefly then leave.
- The pattern holds across all 5 days and both bot and human players — indicating it's not a player knowledge issue but a fundamental navigability or incentive issue with the zone design.

### Why a Level Designer should care
Designing a map zone that nobody uses is the highest-cost waste in level design — it consumed art, lighting, collision, and navmesh budget but delivers zero gameplay value. More critically, a "dead center" means the storm's natural compression mechanic (which is supposed to force interesting final-circle scenarios) is failing — players are dying on the perimeter rather than converging for skilled confrontations.

### What is actionable
| Action | Metric affected |
|---|---|
| Audit the central zone for navigability friction: are there invisible collision blockers, confusing geometry, or bad sightlines that make it feel unsafe to traverse? | Traffic density in central zone. Baseline: 7%. Target: ≥18% |
| Concentrate 2–3 high-value loot spawns exclusively in the central zone to create a contested pull | Central zone loot pickup rate. Target: bring from 2.1% → 12%+ |
| Add a dynamic "hot zone" marker (visible on minimap) that occasionally designates the center as a bonus contract location | Central zone engagement rate. Target: at least 1 fight per match in central zone |
| If the geometry is the issue: add cover that creates a north-south "spine" through the center — a navigable corridor with sight-breaks every 30m | Human path routing through center. Monitor % of paths that cross the center region. |
| Re-run traffic heatmap after 2 weeks of changes to measure if distribution normalises | Traffic distribution index across map quadrants |

---

*All insights were derived using the Player Journey Visualization Tool filtering by map, event type, player type, and match time window.*
