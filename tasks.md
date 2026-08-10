# TODO

Done items do not stay on the board. When one closes, move it — with its date and closing note —
to `tasks/done-archive.md`, which holds nothing actionable. Exception: a done step of a task that is
still open stays put, since archiving it strips the remaining open step of the context saying what
was already settled. A cluster moves to the archive whole, once its last step closes.

- kitchen unload dishwasher with 0 steps, no need to move. drawers with holders maybe, or just the over-kitchen thing.
- Research porcelanic materials for the countertop. Porcelanic (sintered stone / porcelain slab) is heat-resistant, chemical-resistant, scratch-resistant, and cheap compared to natural stone. Investigate brands (Neolith, Dekton, Laminam), thickness options, edge finishing, and cost per m2. Add findings to docs.

1. Create a Central Glossary

  You have a good list of acronyms in reference.md. As the project grows, you'll likely have more specialized terms. I suggest creating a dedicated glossary.md page.
  This would provide a single, easy-to-find place for all definitions, keeping your other documents cleaner and more focused on their main topic.


- GYM goes at -1, stable temperature and free space for leisure and noise. Could go elsewhere though.
- Add photos about outside wall options: maintenance free, pretty, durable: from Photos.
- add electric shower to bathroom https://youtu.be/jNqdgE4KyEY?si=njrhT6MRI48vuRZq 
    - No wait for hot water, cheaper. It's just better.
- Try rendair.ai
- Try DraftedAI (drafted.ai) — draw a shape, define rooms, set constraints; it generates floor plans, elevations and 3D designs. Y Combinator says 120,000 people made 325,000+ designs in the month to 2026-05-29. Source: https://x.com/ycombinator/status/2060390756154769500
    - Evaluated 2026-08-04 and parked; not worth more time for now. Free, metric, exports CAD/BIM/PDF. Single-storey only (multi-storey and basement are waitlisted), so it cannot express the -1 / 0 / +1 / attic split. No workshop, music room or gym in its room catalog. Room sizes are S/M/L presets only. Every design it makes is publicly readable with the creator's name on it. Details in history.md.
- Decide the target floor area and lot size for the house. Nothing in docs/ states either, yet every plan generator asks for them first. Working assumption used so far: ~200 m2 heated over 3 levels on a ~1000 m2 lot (see history.md, 2026-08-04).
- Fix the compass mapping for the ground floor. The layout is agreed in plan-view terms (garage entry left, human entry top, kitchen right, garden continuing out from the right where the kitchen opens to eat outdoors), but which side is south is not stated. docs/index.md currently says the entrance is east with "the kitchen at the west of the entrance", and docs/layout/index.md says cars enter at the north; those two statements and the plan-view arrangement need to be reconciled into one compass-anchored description.
- Resolve the east-end conflict between the bedroom and the garage/workshop. The bedroom wants east glazing to wake with the sunrise (docs/layout/bedroom.md); the workshop shares its door with the garage and wants vehicle access (docs/layout/index.md). On one storey they compete for the same end of the house.
- Pergolas bioclimaticas
- Mid Air woven playground? https://youtube.com/shorts/vfMidFUS3jE?si=zkaldV6lb_U6OpqP
- Wood stove? Nope, we had at home for years and didn't use it. Maybe in the attic, but not inside.
- All the cables and tubing exposed, like a garage tray. Easy maintenance and modification
- Corners seem annoying, but they're the ideal places for tables. Triangle or curvy shaped, go around you.
- Close the kitchen? separate room or some glass, to isolate smoke and noise. But eat there, so keep big.
- Underground pipe for thermal mass? T is constant about 1m below surface.
- Awning (heat) + Curtain (darkness) > Blinds (Noisy when closing at night and break). Window with no coating, let the heat in for winter.
- Add requirements for DANA, ridiculous amounts of water with high speed, depending on placement.
- Develop the score calculation software in `tools/score_calculator.py`.
- Location scoring: layer learned spatial embeddings on top of the climate/horizon/Köppen filters in `docs/location.md`.
    - Stage 1 (regional): existing CHELSA / Köppen / horizon / political filters cut the globe to viable lat/lon regions.
    - Stage 2 (neighborhood): use Google Earth AI embeddings to rank neighborhoods inside surviving regions.
        - **S2Vec** — built environment (buildings, roads, businesses, transit) → predicts income, density, etc. Replaces hand-wavy "free country with powerful economy" with actual neighborhood features.
        - **RS-MaMMUT** — satellite imagery (vegetation, terrain).
        - **PDFM** — population dynamics.
        - Best results in the paper come from fusing S2Vec + satellite embeddings.
    - Lets us express things current filters can't: "quiet but ≤X min from services", "low-rise residential next to a park", as nearest-neighbor queries in embedding space.
    - TODO before committing to it: check whether S2Vec weights / API are publicly available (research paper from Google, Apr 2026). Source: https://x.com/yohaniddawela/status/2047651290432389291
- Si vamos a poner una valla alrededor de la casa, 
- If we're going to put a fence around the house, the house should be part of the fence (part of the perimeter), so we save an extra door to have to open everyday, we save time, and also that space and extra brick. You can look at USA houses with no fence, norway ones where the fence turns inside creating an exposed entrance zone, so the house is not so close to the street, or just make it right there. In cities buildings are huge and it's no problem.