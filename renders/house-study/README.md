# House study

## Interactive viewer

In this directory run `npm ci` once, then `npm start` and open [the local viewer](http://127.0.0.1:8766/). It loads the Blender export `house.glb` through Three.js.

Choose **West · site profile** to compare slopes, **Roof and terrace** to inspect the two solar planes, or **Ground floor** to compare winter and summer noon. **Show up to** cuts the model horizontally. The sun presets use local solar time at an illustrative latitude of 41° N with an unobstructed horizon. Transparent glazing admits direct light in the viewer. Changing the sun affects the shadows, not the geometry.

**Orbit** rotates around the house. **Walk** uses the room viewer's controls. Drag to look, scroll with two fingers to move, pinch or Shift-scroll to change height. WASD moves horizontally and Q/E changes height. The camera can pass through walls. Select a view to reset its position.

## Blender

Open `house.blend` in Blender 5.1. In the Outliner filter, enable the monitor and camera columns. Use both switches together on each collection. Choose either SiteSlope (default) or SiteFlat, then PergolaEast (default), PergolaSouth or neither. Hide Roof, Attic and Envelope to look inside. The GLB contains every alternative enabled so the viewer can switch them independently.

## Working assumptions

- Metres, east +X, north +Y, up +Z. Turning drawing 2 so north points up places the kitchen and garden south, the pedestrian entrance east and the workshop directly on the northern road. This is a working orientation pending a site.
- The 11 × 16 m footprint on a 30 × 33 m plot tests fit. The large attic and basement leave substantially more floor area than the early 200 m² estimate. The two terrain options share a level pad. Only the garden beyond the 3 m deck changes, with an illustrative 15% fall over 14 m (2.1 m drop). A hillside reaching the house would require a new section.
- At −3.2 m the gym and play space share an enclosed basement. At 0 m the south kitchen opens onto the deck beside a southeast laundry/bathroom. The double-height workshop has one internal door and a 6 × 3.6 m road opening. At +3.2 m a loft overlooks the central void between the southwest music room and the laundry roof. A separate east bedroom sits north of the laundry. The attic and 2.65 × 6.9 m terrace share a continuous level slab at +7.6 m.
- The solar pitches of about 12° and 7° leave room for the terrace and attic. The 2.2 m south overhang tests shade. Panel rectangles indicate coverage. This is a spatial study. Site conditions, solar yield, structure, waterproofing and egress need separate assessment. Stairs, guards, screens and door leaves are schematic. Fixtures, furniture and planting are deferred.

## Checks

- Reviewed the southeast, east, west overhead and north views. The build checks all 110 panel faces for southward tilt and contact with the roof backing. The lower roof ends below the terrace slab. Terrain stops outside the basement, meets the workshop slab underside and leaves a 20 mm road threshold.
- Blender ray checks sampled the open south slider, the 1.18 m aisle north of the stair, approaches to the music room and bedroom and the attic route to the terrace at three heights. Closed leaves show intended openings. The checks cover the sampled lines only.
- With the east pergola, rays from the east façade at Y = −3 m cleared the structure at 1.5 and 4.7 m above the ground floor for a 17.7° eastern sun. At X = −1 m the overhang blocked a 70° southern sun at 0.2, 1.5 and 4.7 m. At 25° the lower two samples received sun and the upper one remained shaded.

In a second check at 41° N, the 2.2 m overhang and transom shaded all 12 sampled points on the south glazing at summer noon. At winter noon, all 12 had a clear ray to the sun. The samples were 0.5, 1.5 and 2.5 m above the ground floor at four positions from X = −1.5 to +1.5 m, just inside the glazing. The test excluded transparent surfaces. At 09:00 solar time on the equinox, six samples at the east bedroom window had clear rays. The solid entrance leaf blocked all three rays tested directly behind it. The adjacent glazing and fanlight still admit light.

## Rebuild

Run from this directory. The script replaces the Blender file and GLB. The optional final arguments also regenerate four PNG views.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b -t 6 --python-exit-code 1 -P build.py -- --views
```
