# Set by hand, per village

`hand/<id>.py` holds everything about one village that does not come out of the open data by itself. Every name is optional. Houtvenne is older than this folder: its hand-made parts live in `btypes.py`, `houses.py`, `landmarks.py` and `streetfronts.py`, which are good examples to copy from. Work on one village only touches its own file here, its own folder `web/public/data/<id>/`, and nothing shared.

| Name | What it is | Used by |
|---|---|---|
| `OV` | `{OIDN: dict}` colours, materials and front openings of single buildings, as in `btypes.OV` and `houses.py` | btypes |
| `BUILD` | `{OIDN: function(g,M,DT,g0,zb,col)}` buildings modelled completely, as in `streetfronts.FRONTS` | buildings |
| `EXTRA`, `PROPS` | `{OIDN: function}` things added to a generated building | buildings |
| `SITES` | `{-2, -3, ..: ((x,z), function(M,DT,col))}` things that stand on their own | buildings |
| `PAVED`, `SEEN` | forecourts `(frame,s0,s1,t0,t1)`, paved polygons | faces, yards |
| `GREEN` | `(hedges, trees, circles to clear)` | nature |
| `NOCAR` | `(frame,s,t,radius)` no parked cars here | life |
| `KIND`, `RED` | `(x, z, kind)` corrected street part, `(x, z, carriageway x, z, width)` red cycle strip | faces |
| `PATHS` | `([(x,z), ..], width, kind)` path that the land register does not draw apart from its verge; `road` is asphalt, `verge` a green island cut out of the road | faces, ground |
| `NOPROP` | `(x, z)` mapped street furniture that is not there | nature |
| `FLAT` | `([(x,z), ..], margin)` ground levelled since the height scan | ground |
| `NOPITCH` | `[(x,z)]` middle of sports fields that are no longer there | nature |
| `CONC`, `WIRED`, `SECOND`, `CENTRE` | names of streets: concrete, with overhead wires, with edge lines, with a centre line. Without them they are read from OpenStreetMap | nature, marks |
| `SLABS` | names of streets that are concrete whatever OpenStreetMap says, on top of `CONC` | ground, marks, nature |
| `PLACES`, `MOVED`, `GONE` | extra places on the map, corrections `{name: dict}`, names to leave out | nature |
| `START`, `RIDES`, `PIGEONS`, `SECRET`, `TEXT` | goals of the village | goals |

The functions can use every helper of `buildings.py`, `landmarks.py` and `streetfronts.py` without importing them: `buildings.py` hands them over. Coordinates are metres east (x) and south (z) of the church of Houtvenne, for every village.
Signs stay blank: no logos, brand names or lettering. Street View is only looked at; nothing from it is copied.
