# Houtvenne in 3D

A bicycle ride through a 3D replica of Houtvenne (Hulshout, Belgium): 2.35 x 4.2 km, built from open geodata. The neighbouring village of Ramsel joins it in the south-east (2 x 2.4 km) with its church, shops, schools and other pinned places modelled by hand after how they look on site.

**Play online:** https://opivankristovi.github.io/houtvenne-3d/ (computer, tablet or recent phone; loads map data while you ride)

**Run it yourself:** double-click `start.bat` (needs Node.js), or run `npm run dev` in `web`.

## Controls
W/S pedal and brake, A/D steer, Shift sprint, Space bell, C camera, M map (click to jump there), J logbook, T one hour later, L lights, R back to the road, H photo mode, Esc pause. A gamepad should also work, but has not been tested with real hardware.

**Touch screens:** slide the left thumb to steer; hold Pedal with the right thumb and slide up to Sprint or left to Brake. Drag the view to look around, pinch to zoom, tap the minimap for the map; bell, camera, lights and pause are at the top right. Phones start at low graphics quality, which you can raise in the pause menu.

`?q=low|medium|high|ultra` in the address picks the graphics quality, `?t=21.5` the time of day.

## Things to do
The logbook (J, or the book button at the top right) keeps 32 achievements, 35 places to discover (10 of them hidden, with a clue), 24 lost racing pigeons that fly home when you ring your bell next to them, 61 streets to ride and five timed rides with medals. Achievements unlock colours for the bike and the jacket. After a jump on the map, places count again once you have ridden 120 metres. Progress is stored in the browser only.

Ramsel has goals of its own: places, 16 pigeons, streets and four timed rides, on their own page of the logbook. The achievements only count Houtvenne.

## What is real and what is invented
- Real: street layout, road and pavement outlines, building outlines, terrain, building heights and most roof shapes, positions of trees and hedges (LiDAR from about 2013-2015), lamp and utility poles, ground colours (aerial photo).
- Modelled by hand: the Sint-Adrianus church, and in `pipeline/landmarks.py` the pharmacy, the football club grounds (stand, goals, boards, floodlights, gate), the front of the Pallieterhoeve, and the shops, bakeries, cafe, garden centre, showrooms, doctors' practice, tennis canteen and other businesses along the Provinciebaan and in the centre (shop signs are left blank on purpose). `pipeline/streetfronts.py` holds the fronts of the pinned places as seen from the street (pharmacy, night shop, cafe, butcher, snack bar, both chapels, rectory), with the things that stand in front of them, their paving and their hedges. Set by hand after comparing with photos (`pipeline/btypes.py`): the primary school, the Centrum hall, the Strokapel, the shops and flats around the church square, the clubhouse and the larger farms. About 55 house fronts along the Langestraat, Vennekensstraat and J. Verlooyplein are laid out one by one after photos (`pipeline/houses.py`); other houses have the right shape but invented windows and doors.
- Houses built or rebuilt after the height scan have an estimated height and roof. Paved drives and yards are detected from the aerial photo, so some are missing or slightly too large. Where no drive was visible, the most likely route from the house to the street is drawn. Road markings follow the OpenStreetMap tags and measurements in the aerial photo; give-way lines can be a few metres off. Trees felled since the height scan are removed only where the photo is clear about it, so some are still there.
- Invented but plausible: windows, doors and brick colours of all other buildings, shop fronts elsewhere, dormers, wires, parked cars, style and position of the street-name plates, the pigeons, the ride gates, and everything outside the mapped rectangle.
- Google Street View was only looked at for comparison. No Google imagery is included.

## Rebuilding the data
Python environment `.venv`; `python pipeline/build.py houtvenne` or `python pipeline/build.py ramsel` runs every step for one village; add the name of a step to start there. A single step for another village than Houtvenne: set `AREA=ramsel` first.

**Villages.** `pipeline/common.py` lists the villages and their rectangles; Ramsel, Westmeerbeek, Booischot and Begijnendijk are built. Each has its own folder in `data/raw`, `data/work` and `web/public/data` (Houtvenne is in the root of these). What is set by hand for a village goes in `pipeline/hand/<id>.py`, see `pipeline/hand/README.md`. A village overlaps the ones listed before it by 100 m and takes over exactly at their edge, so build them in that order; rebuilding an earlier village means rebuilding its later neighbours too. The last step, `pipeline/join.py`, lets the ground, kerbs and grass of the earlier village run on into its later neighbours; `build.py` runs it for every village concerned. The game reads `areas.json` and loads a village when the rider comes near.

## Sources
(c) OpenStreetMap contributors (ODbL). Digitaal Vlaanderen: GRB, DHMV II, orthophoto. Code uses Three.js (MIT).
