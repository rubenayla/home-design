<!-- consult selectively — grep, never read in full -->
# History

Dated log of what happened and what was learned, oldest-first, at topic level.

## 2026-06-29 — Reference album imported and classified; AI-render workflow scoped

**Reference images.** Pulled the shared Google Photos album of home-design inspiration into
`assets/references/` (301 files: 300 photos + `019_VID_20190903_001445.mp4`). All classified by 6
parallel vision subagents into `assets/references/CATALOG.md` (category · what it shows · design idea),
with an 11-theme synthesis on top. User confirmed **no privacy concern** with the images, so they're
safe to commit/publish if wanted. Currently untracked. The 11 recurring design convictions the album
keeps arguing for: small footprint + big vertical volume (lofts/mezzanines/vaults); dissolve-the-wall
glazing toward the view (sliding/bi-fold/frameless) with adjustable shading; passive-solar-first
(sun-angle/overhang sizing, water-column thermal mass, full Köppen-map set) then HRV + ground-source
heat pump; energy independence baked in (rooftop PV + solar-thermal, Tesla Solar Roof, battery, EV
charging); workshop as a first-class room (French-cleat/pegboard walls, labeled bin grids); one modular
see-through storage system (IKEA SAMLA / BrickBox cubes, cubes double as dividers); consolidated low-tech
wet-zones (curbless trays, wall-hung bidet-jet toilets, plumbing along one wall); prefab/modular delivery
(crane/truck onto a stone plinth); three-legged stools everywhere (stable on uneven floors); design
verified against the human body (turning/reach circles in layouts); and a literal first-principles
outlier — a Mars-habitat competition poster. **Gaps to fill next pull:** structural systems/foundations,
real cost/BOM numbers, fire egress, acoustics, off-grid water/septic.

**Google Photos scrape lesson.** An HTML scrape is NOT a complete enumerator for a GPhotos shared album,
especially videos. Photos + video *posters* live on `lh3.googleusercontent.com/pw/...`; actual video
streams live on a different host, `video-downloads.googleusercontent.com/...`. My regex only matched the
`pw` host, so videos were invisible and I wrongly reported the download as "complete." Worse, those
`video-downloads` URLs are short-lived signed links that return 400/500 to plain `curl` even when fresh —
the endpoint needs the browser's JS/session. **Takeaway:** for GPhotos videos use the logged-in Chrome
(osascript) or a Google Takeout export, and never claim a scrape is "complete" when videos are involved.
The one missed item (`IMG_0361.MOV`, a personal clip) was left out at the user's request; full album =
302 items (300 photos + 2 videos), local set = 301.

**AI-render workflow for the house (my proposal, not yet built).** Claude Design (Beta) is a visual-design
canvas (prototype/slides/document/wireframe/animation) — good for a concept *deck* or landing page of the
project, but NOT a CAD tool and NOT a photoreal image generator; it won't render the house. Claude itself
has no native image generation and no image-gen MCP is connected in this session. So the ideal
"feed everything + iterate against the docs" loop needs a dedicated image model, with a clean split of
labor: **the image model owns the pixels; Claude owns the brief, the reference selection, and the
critique-against-docs loop.** Proposed repo structure: `renders/brief.md` (evolving spec distilled from
CATALOG.md's convictions) → user generates in the chosen tool → outputs land in `renders/vNN/` → Claude
critiques each render against the docs (honors passive-solar overhangs? glazed gable? workshop wing?) →
revise brief → repeat.

Tool options, ranked by goal:
- **Geometry-faithful to the actual plan** → Stable Diffusion / Flux + **ControlNet** (condition on a
  floor-plan line drawing via Canny/edges, or a depth map from a rough Blender/SketchUp massing). Only
  path that keeps *your* real layout instead of drifting to stock-render houses. Runs in ComfyUI /
  Automatic1111, local GPU or hosted (Replicate/RunDiffusion). More setup; that's the price of control.
- **Conversational multi-image iteration ("keep the layout, change the roof")** → Gemini image
  (Nano Banana) or GPT-image.
- **Best aesthetics, fast, refs as style** → Midjourney (`--sref`/`--cref`, image prompts); weak on hard
  geometric control, iteration is re-roll not edit.

**ControlNet (one-liner):** a 2023 add-on for diffusion models that locks output geometry to a structural
input you provide (edges / depth / scribble / segmentation) while text controls style — so a floor plan or
massing model becomes a faithful render of *that* building, consistent across angles and material variants.

**User's available tooling (2026-06-29):** has **Gemini Pro, which includes Nano Banana** — so the
cheapest path right now is Nano Banana for conversational ref-based iteration, no extra setup.
**Open question to resolve:** can Claude drive Nano Banana itself (e.g. via a Gemini API / MCP bridge) to
run the generate→critique loop autonomously, or is the human-in-the-loop hand-off (Claude writes brief →
user generates in Gemini → Claude critiques) the practical path? Also unresolved whether ControlNet's
geometry faithfulness is worth the ComfyUI setup over Nano Banana's easier iteration for this project's
stage. Decide before building `renders/`.

## 2026-06-30 — Nano Banana reachable from Claude Code via `agy` (no API key) — CONFIRMED WORKING

Investigated how to actually drive Nano Banana (Gemini image gen) and **verified an end-to-end path that
needs no separate API key** — it reuses the user's existing Google Antigravity / Gemini Pro OAuth.

**What worked (the recommended path):** the `agy` CLI (Google Antigravity CLI, `/opt/homebrew/bin/agy`,
v1.0.10) is already logged into `ruben.jimenezmejias@gmail.com` and has Nano Banana built in. Claude can
generate images straight from Bash in print mode:
```bash
agy --dangerously-skip-permissions --print-timeout 3m0s \
  -p 'Generate an image: <prompt>. Save it as /abs/path/out.png. Then print only the file path.' </dev/null
```
Test on 2026-06-30 produced a correct 1024×1024 PNG (red circle on textured paper) in ~one run. So the
full **generate → critique-against-docs → regenerate loop can be autonomous** — no human hand-off, no key.
Notes: `agy` backgrounds for ~1–2 min per image; it's an agent, so phrase the prompt as "generate AND
save to <abs path>, then print the path". `agy models` lists only text models (Gemini 3.5 Flash, 3.1 Pro,
Claude, GPT-OSS) because image gen is a *tool* it invokes, not a selectable model.

**Two fallback paths (documented, not needed unless the `agy` route breaks):**
- **`nano-banana-antigravity` skill** (github.com/sundial-org/awesome-openclaw-skills,
  `skills/nano-banana-antigravity/scripts/generate_image.py`, 417 lines). Reads a `google-antigravity`
  OAuth *refresh* token, refreshes it at `oauth2.googleapis.com/token`, then POSTs to Google's CloudCode
  API (`cloudcode-pa.googleapis.com`) with `IMAGE_MODEL_PRO` (Nano Banana Pro / Gemini 3 Pro Image),
  falling back to regular Nano Banana. Flags: `-p` prompt, `-f` filename, `-i` input image (repeatable,
  for edits/composites), `-a` aspect ratio (1:1…21:9), `-r` resolution (1K/2K/4K). No API key — BUT it
  expects creds at OpenClaw/opencode paths (`~/.openclaw/...`, `~/.config/opencode/antigravity-accounts.json`);
  the user's token lives in Google's `agy`/`~/.gemini` store, so this script would need its cred-loader
  re-pointed to work. Saved a copy at `/tmp/generate_image.py` during the investigation.
- **Direct Gemini API** via `google-genai` SDK, model id `gemini-2.5-flash-image`. Cleanest/most robust
  but needs a *separate free* API key from aistudio.google.com (free tier ~500 images/day at 1024², a
  different credential from the Gemini Pro subscription). `genai.Client()` reads `GEMINI_API_KEY` from env;
  pass reference images as base64 `image` parts in `interactions.create(...)` for editing/iteration. Each
  paid image ≈ 1290 output tokens ≈ $0.039.

**Nano Banana capabilities relevant to the house loop:** text→image + image editing, fuses up to ~20
reference images while holding subject identity across edits (good for "keep the layout, change the roof"),
SynthID invisible watermark on all output.

**Decision:** use the **`agy` print-mode path** for the `renders/` loop — zero setup, reuses the existing
subscription, fully autonomous. Still TBD whether to feed it a floor-plan/massing image (`-i`-style ref)
for geometry fidelity vs. pure-prompt concept exploration; start with concept exploration.

**Convention note:** this repo (and all of the user's repos) keeps `history.md` in the **repo ROOT**, not
in `.agents/`. Moved here 2026-06-30.

## 2026-07-04 — 3D approach: hand-coded Three.js failed; AI-image→CAD not ready; use floor-plan tools

**What happened.** Built a parametric Three.js massing model (`renders/3d/`, orbit + dimension sliders +
movable sun + N/S/E/W labels). It works for *massing*, but hand-placing boxes by typed coordinates
produced repeated geometry bugs: the solar roof was tilted the wrong way (flipped `rotation.x` sign) and
sheared off as a floating slab; the pergola landed east instead of south; the roof/terrace clipped the
floor. User (rightly) lost confidence that hand-coded geometry scales to a detailed multi-room house with
doors without clashing. See `.agents/error-log.md` 2026-07-04 (I saw the roof bug in my own screenshot and
rationalized it as "cosmetic").

**Investigation — is AI-CAD-from-images ready? Verdict: NO for an editable building model.**
- *Image → editable parametric CAD*: **GenCAD** (MIT, 2026) does exactly this but is research-only (no
  product/API) and needs clean isometric CAD line-drawings, not photos/renders. Not usable.
- *Text/image → parametric CAD*: **Zoo.dev / KittyCAD** is the real leader (free tier, precise B-Rep via
  their KCL language) but scoped to mechanical *parts*; explicitly "not there yet" for complex multi-body
  assemblies and "dimensional accuracy cannot be expected." A house is out of scope. Consensus: hybrid
  AI+human, not autonomous.
- *Image → 3D mesh*: **Meshy / Tripo / Rodin** are fast and mature but output a frozen, non-editable,
  irregular-topology "blob roughly the right shape" — a photo in 3D, not a design.

**What IS ready for rooms/doors/no-clash: floor-plan-based building tools** (building-aware walls/doors/
windows primitives, so geometry can't clash like hand-placed boxes; many export BIM/CAD): **Planner5D**,
**Snaptrude** (BIM), **Drafted** (DXF/GLB/IFC export), **Maket**, **Arcadium 3D** (free). These are WYSIWYG
apps the USER drives — I can't operate them.

**Blender:** a good Blender MCP DOES exist (`ahujasid/blender-mcp` + official `blender.org/lab/mcp-server/`)
— create/modify objects, materials, scene inspection, and **arbitrary Python exec**. It's just NOT
connected in this session's config (servers here: fusion360, kicad, playwright, notion, qmd, gmail/cal/
drive, whatsapp, telegram, voicemode). Even if connected, it wouldn't fix clashing: it's freeform mesh
authoring (same as the Three.js trap), with **no building-aware constraints and no clash detection**.
Fusion 360's MCP (already connected) is better for the "no crash" goal because it exposes
**`check_interference` + `measure_distance`** — programmatic collision verification Blender-MCP lacks.
Blender + **Bonsai (BlenderBIM)** / **Archipack** is real architecture but steep, and driving those
reliably through the MCP's Python exec is brittle. Blender's real value here: rendering/animation of a
model produced elsewhere.

**Decided division of labour:** keep the simple 3D model for **massing/orientation/sun only**; do detailed
rooms/doors in a **floor-plan tool the user drives**; I stay on `docs/`, translating them into a clean
floor-plan spec (per-floor room list, dimensions, adjacencies, orientation) and critiquing output — no
hand-placed geometry.

## 2026-07-10 — UV glazing idea killed: no quartz windows, and a factual error fixed

**The idea.** Since normal glass passes UVA (carcinogenic, photoaging) and blocks UVB (vitamin D),
swap the glazing for quartz/fused silica so UVB comes through. Get the benefit, drop the harm.

**Why it fails.** Three independent reasons, any one sufficient:

1. **The bands are backwards.** UVB is the *more* carcinogenic band, not the safe one — absorbed
   directly by DNA, forms pyrimidine dimers, ~1000x more erythemally effective per unit energy than
   UVA. The plan adds the dangerous band while UVA still comes through regardless. And "UVA has no
   benefit" is contested (Weller et al.: UVA mobilises nitric oxide from skin stores, lowers BP).
2. **Low sun carries no UVB.** Ozone path length grows fast as elevation drops; below ~30° solar
   elevation there is essentially no vitamin D synthesis ("shadow longer than you are tall"). Above
   ~35° latitude that means a vitamin D winter — nothing, even naked outdoors at noon. Our location
   filters target 30–60° latitude, so the site will be in that band. The intuition that "we only get
   direct sun in winter at low elevation, so it'd be a safe small dose" is exactly inverted: that is
   when the UVB is *absent*.
3. **Dose = risk.** Vitamin D synthesis saturates (previtamin D3 → inert lumisterol/tachysterol, capped
   at ~10–15% of 7-DHC); DNA damage doesn't. A useful dose is ~1/3 MED over ~25% of body surface,
   several times weekly; face and hands is <10%. Every minute past the plateau is pure risk, zero return.

**Correction, same day — the geometry argument I first gave was wrong.** I originally wrote that a
vertical pane's "cosine factor cuts the beam to under a third," so the window rejects UVB when UVB exists.
That conflates flux with irradiance: the cosine governs how much flux *enters* (hence the **size of the
sunlit floor patch**), not the irradiance inside it. Skin in the patch receives outdoor irradiance ×
transmittance. Recomputed for Madrid at solstice noon (73° elevation, fused silica n≈1.487 @ 300 nm):
T ≈ 0.62 over two surfaces; ≈ **0.46 of the outdoor dose rate** once the pane's half-sky view of diffuse
UVB is counted (≈2.2× the exposure time); a 3×2.5 m pane throws a **1.4 m² patch, 0.76 m deep**. Lying in
it indoors at midday with large skin area **does** work. The user proposed exactly that and was right —
I had reached the correct conclusion via a wrong argument. See `.agents/error-log.md`.

**What actually kills it — season, not geometry.** The pane transmits UVB only when the sun is high,
i.e. summer: the season you are least likely to be deficient, when incidental exposure already saturates
you and stepping outside costs nothing. In winter, when deficiency bites, elevation drops below threshold
and it transmits **zero**. It works when it isn't needed and fails when it is; the filter is stratospheric
ozone, not the glass. Plus the 0.76 m sun patch sits against the glass at July noon — a no-low-e,
no-double-glazing, no-solar-control thermal hole in the exact wall that should carry solar-control glazing.

**Better answer, already in the plan:** a screened corner of the [rooftop](docs/layout/rooftop.md).
Full sky (all the diffuse UVB the pane discards), better dose rate, complete privacy, zero glazing
compromise, no extra cost. If the appeal of "indoors" is convenience rather than privacy, the 311 nm lamp
dominates the window on every axis — it also works in winter.

Practical killers on top: fused silica is optical stock (orders of magnitude over float glass; large
architectural panes possibly not manufactured — not priced), no low-e, no double glazing, conflicts
with safety-glazing codes, and it **solarizes** (colour centres slowly cut UV transmission, so it
degrades at its only job). It contradicts every other glass decision on the glazing page.

**Instead:** vitamin D3 1000–2000 IU/day (a few euros a year); or a narrowband 311 nm UVB lamp
(Sperti, Philips TL01) which delivers a known dose in ~5 min; or UV-blocking film on normal glass if
UVA is the real concern.

**Error found and fixed.** `docs/reference.md` claimed *"Quartz glass (normal glass, silicon oxide),
let all UV through"* — conflating quartz glass with normal glass. They are both SiO₂ but transmit
completely differently (quartz ~200 nm cutoff, soda-lime ~320 nm). That conflation is what made the
whole plan look workable. Ordinary glass blocks UV because of trace iron and the Na/Ca network
modifiers, not because of the silica — pure SiO₂ is clear to ~140 nm. Also corrected there: laminated
glass blocks UVA out to ~380 nm; Starphire is low-iron float, not quartz; standard acrylic cuts off
~375 nm (only UV-transmitting grades like OP-4 reach ~280 nm).

**Landed:** decision + reasoning in `docs/glazing.md` (new "UV: don't glaze for vitamin D" section),
`docs/reference.md` wall-material note corrected, and the open aspiration in `docs/index.md`
("I want only UVB through") marked resolved with a link.

## 2026-07-16 — Task boards merged into one at the repo root

The repo had two competing task boards: `tasks.md` in the root (35 lines, a flat `# TODO` list) and
`.agents/tasks.md` (13 lines, a TODO / In Progress / Done kanban). They were merged into the root
file and `.agents/tasks.md` was deleted.

**Rationale:** tasks are the project's tasks regardless of who does them; two tasks.md files only
produce duplicates and stale entries. One `tasks.md` per repo root is now the rule, with no
`.agents/tasks.md` — stated in `AGENTS.md`.

**Duplicated across both boards (3 of the 4 `.agents/` items).** Each of these existed in the root
list already, and the `.agents/` copy even annotated itself "(referenced in TODO.md)" — they had been
transcribed from the root board, which is exactly the failure mode the split caused:
- *Create glossary.md* — root's version is more detailed (explains the acronym list in
  `reference.md` as the reason). Root's kept.
- *Add electric shower documentation* — root's version carries the source video URL and the
  reasoning ("no wait for hot water, cheaper"). Root's kept.
- *Add outside wall options with photos* — root's version names where the photos come from
  ("from Photos"). Root's kept.

**Merged in (1 item, unique to `.agents/`):** research porcelanic (sintered stone / porcelain slab)
countertop materials — brands, thickness, edge finishing, cost per m2. Placed next to the other
kitchen item.

**Nothing judged stale and nothing dropped.** The `.agents/` board's In Progress and Done sections
were both empty, so no completed or abandoned work needed preserving; all 4 items were live.

## 2026-08-04 — First working size assumption (~200 m², 1000 m² lot), for AI plan generators

Tried DraftedAI (`https://www.drafted.ai`), an AI floor-plan generator promoted by Y Combinator on
2026-05-29. It is free — its own FAQ says "Drafted is completely free… download your plan as a PDF,
CAD, or BIM file, all for free" — and the signup page repeats "No hidden in-app purchases or credit
limits". The company raised $17.5M and press coverage says it plans to sell buildable plan packages
at roughly $1,000–$2,000 later, so the free tool is the funnel. Its FAQ also says the output is for
the schematic phase only and an architect/engineer is still needed for permitting.

**The gap this exposed:** the docs specify rooms, adjacency and orientation in detail but state no
floor area, footprint or lot size anywhere. Any plan generator needs those as its first input.

**Working assumption chosen (not a final decision):**
- House ≈ 200 m² total over 3 levels, ≈ 60–70 m² footprint per floor:
  - level −1: play/living room (dark, isolated, close to the kitchen)
  - level 0: entrance (east), kitchen, bathroom, workshop + garage (shared door)
  - level +1: loft workspace, bedroom, instrument room
  - plus attic (north side, under the non-solar roof slope) and rooftop
- Lot ≈ 1000 m² (~30 × 33 m): house pushed to the north edge, evergreen screen north and west,
  low deciduous fruit trees on the lower south side, car access from the north.

Both numbers are placeholders picked to get generated plans to react to, not a target to build to.

### What Drafted actually did (2026-08-04 session)

Ran a full pass: room list → house shape → room placement → 5 generated plans. Project "Ruben House",
metric units. Room list (17 entries incl. 2 auto-inserted hallways): Primary Bed S 13.6, Primary Bath
L 12.7, Primary Closet L 8.9, Kitchen L 25.3, Pantry L 6.0, Living L 41.1, Den M 18.8, Office M 15.1
×2, Garage L 57.5, Mudroom M 6.9, Utility Closet M 2.1, Storage M 9.2, Front Porch M 21.3, Outdoor
Living S 25.7. Heated 192 m², total 303 m². Shape chosen from its presets: 29.26 m wide × 9.65 m deep
main bar (long east–west, so one long roof slope can face south), garage bumped out at one end,
covered porch bump on the long front side. Generated plans came out at ~189–192 m² heated.

**Limits hit:**
- **Single-storey only.** Multi-storey and basement are behind a waitlist ("We only support
  single-story homes for now"), so the −1 / 0 / +1 / attic split cannot be modelled at all. Everything
  got flattened onto one floor.
- **No workshop, music room or gym in the room catalog.** The full catalog is: Primary Bed, Bedroom,
  Primary Bath, Bathroom, Primary Closet, Bed Closet, Kitchen, Dining, Breakfast Nook, Pantry, Living,
  Family Room, Den, Sunroom, Foyer, Front Porch, Outdoor Living, Office, Garage, Laundry, Mudroom,
  Utility Closet, Storage. Garage stood in for the workshop and Den for the instrument room.
- **Room sizes are S/M/L presets, not numbers.** Pantry maxes out at 6.04 m², far short of the
  "huge food shelving" the kitchen notes call for.
- **It overrides hand-placed rooms.** The bathroom was placed on the south wall and the generator
  moved it to the west end in scheme A; kitchen and bedroom placements survived roughly.
- **Every design is public.** Fetching `https://www.drafted.ai/app/drafts/<id>` while logged out
  returns the full plan, the render and "Created by Rubén". Titles read like SEO pages
  ("Free 1BR 0BA Bright House Plan").

**Design tension it surfaced:** the bedroom wants east glazing for sunrise, but the garage/workshop
also wants the end of the bar closest to vehicle access. On a single-storey east–west bar they
compete for the same east end. In the 3-level version this resolves by putting the bedroom upstairs.

### Level-0-only run in Drafted (2026-08-04, second design)

Since Drafted is single-storey, the plan is to run one project per level. This was the ground floor:
entrance and stair core, kitchen, pantry, bathroom + dressing, workshop/garage, utility, storage,
east porch, terrace. Bedroom, offices and the piano room belong on +1; the play room on −1.

**Custom footprints do work.** "Start my own" in the shape picker gives an editable rectangle with
drag handles on each wall. Dragging a wall segment (rather than a corner) cuts a step into the
outline, so an L-shape is easy. The footprint drawn for level 0, to reuse on the other levels:
- main block **10.39 m × 11.79 m** (≈122 m²) — the part that repeats on −1 and +1
- workshop/garage wing **7.57 m × 8.25 m** (≈62 m²) — single-storey, attached along one long side
- overall bounding box 17.96 m × 15.06 m; enclosed area 184.88 m²; plus porch 21.3 m² and terrace
  25.7 m² outside it

**At least one bedroom is mandatory.** Primary Bed cannot be removed — the − button refuses to go
below 1 and the room card offers no Delete. So the ground floor carries a bedroom whether or not the
design wants one. Treated it as the guest room (the instrument-room notes already say it may double
as a guest room), at S = 13.56 m².

**The generator invents rooms that are not in the list.** The room list had 13 entries; scheme A came
back with 15, having added a second Bathroom, a Closet and a Bedroom to fill the footprint. So the
room list is a floor, not a ceiling.

**It also ignores which limb of the footprint a room belongs in.** Scheme B put a 10.13 × 11.43 m
garage (115 m²) in the main block and left the wing for living space — the opposite of the intent.
Scheme A got it right. So expect to sift schemes rather than trust any single one.

**Stair core:** Drafted has no stairs element at all, so the Foyer room (M, 13.19 m²) stands in for
the entrance-plus-stair core. Nothing in the tool enforces that it lands in the same spot on each
level — that has to be checked by eye across the three exports.

### Corrections to the level-0 layout (2026-08-04)

Rubén corrected the ground-floor arrangement after seeing the first schemes:

- **Floor 0 has no bed at all.** The bedroom belongs on floor +1. The bedroom that appears on the
  ground-floor plans is not a design choice — Drafted refuses to go below one bedroom (the − control
  on Primary Bed stops at 1 and its room card offers no Delete, unlike every other room). Re-checked
  with a 6-room list as well as a 2-room list; same result both times.
- **Arrangement, in plan-view terms:** garage entry on the left, human entry at the top, kitchen on
  the right. The main living space and garden start from the right-hand side of the house: the
  kitchen can be opened up to eat outdoors, and the garden continues out from there.

**Open contradiction with the written docs.** `docs/index.md` says the entrance is at the east with
"the kitchen at the west of the entrance", and `docs/layout/index.md` says cars enter at the north.
The corrected arrangement puts the kitchen and garden on the opposite side of the entry from the
garage, which is a different relationship. Whether "right" means south or east has not been stated,
so the compass mapping is still open. Filed in `tasks.md`.

### Corrected level-0 run, and a possible constraint on the porch (2026-08-04)

Rebuilt the ground floor with the corrected arrangement: workshop/garage wing on the left, kitchen on
the right opening onto the terrace, garden continuing out from that side. Footprint kept as before but
mirrored — wing on the left (7.32 × 7.52 m as placed), main block on the right, 181 m² enclosed,
110 m² heated, 12 rooms.

**Two generation runs failed outright** ("Failed — no result" for all five schemes) with the Front
Porch placed on the Back side of the canvas, which is where the human entrance was meant to go. The
run succeeded immediately after the porch was moved to the Front side, everything else unchanged.
Two failures with the porch at Back and one success with it at Front is suggestive, not proof — the
queue was also visibly slower at the time, so a backend hiccup cannot be ruled out. Worth retesting
before treating "Front Porch must sit on the Front side" as a rule.

**Consequence for reading the plan:** the successful plan has the entrance at the bottom of the
drawing rather than the top. Garage-left and kitchen-right are as intended, so the layout matches the
brief up to a vertical flip of the page.

### Verdict: Drafted parked (2026-08-04)

Stopping here — the tool costs more effort than the plans are worth at this stage. What made it slow:
the single-storey limit forces one project per level with nothing tying the levels together; at least
one bedroom is mandatory even on a floor that should have none; room sizes are S/M/L presets rather
than numbers; the generator adds rooms that were not asked for and ignores which limb of the footprint
a room belongs in; hand-placed rooms get overridden; and two runs failed outright with no explanation.

What is worth keeping from it: the footprint dimensions worked out here (main block ~10.4 × 11.8 m
repeating on each level, plus a single-storey workshop/garage wing ~7.3 × 7.5 m), the ground-floor room
programme at ~110 m² heated, and the confirmation that ~200 m² over three levels is too small for the
programme as written. Three designs remain in the account at
`https://www.drafted.ai/app/studio/projects/73497` if anyone wants to revisit; note that everything
published there is publicly readable.

### Repository kept public (2026-08-04)

Considered making the repo private, decided against it — it stays public. Related: designs published
to Drafted are publicly readable too (see the Drafted entries above), so nothing about this project is
being treated as private.

## 2026-12-30 — Preprinted labels for a shared box inventory

The inventory should work when several people add boxes independently and boxes end up in different
rooms or houses. A box keeps its identity when it moves or its contents change. Anyone can label it
offline and record its contents and last known location later.

Preprint sheets of stickers with one universally unique identifier (UUID) per sticker. Encode the
full UUID in a QR code and print its first six hexadecimal characters in uppercase underneath, such
as `7A3F2C`. The printed prefix is easy to read aloud or type into an inventory search. It comes
directly from the full identifier.

Keep a shared record of every printed prefix, including unused stickers. When preparing a sheet,
discard any generated UUID whose prefix is already in that record or on the new sheet. Record the
new prefixes before distributing the stickers. This check happens when making sheets, so anyone can
label a box by taking the next unused sticker without consulting the inventory.

## 2026-12-30 — Wardrobe access and inventory handling

The [revised wardrobe concept](renders/wardrobe.png) puts a daily rotation of shirts and trousers,
a removable clear T-shirt bin, and shallow lift-out belt trays behind one door. The other clothing
bays retain double rails and full-length hanging. The open aisle provides room to handle boxes.
Check door handing and the inside-corner filler against both adjacent door swings on a measured plan.

Use adjustable inventory shelves, one box deep, with a reachable landing shelf for boxes waiting to
be put away and a full-height compartment for bulky items. Start with matching clear lidded boxes.
Before fixing the cabinet dimensions, mock up one bay with a loaded 45-litre SAMLA box and its lid.
Check that both hands clear the door and hinges, and that someone can pull the box out and turn with
it. The inventory can record just a room or an unknown location while a box is between shelf positions.
