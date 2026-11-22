# Maps

Floor plans as data. Each map is one YAML file in metres. A script draws it
as SVG and checks it.

```
python chronicle/maps/render_map.py chronicle/maps/<name>.yaml
python chronicle/maps/render_map.py --all
```

`--all` renders every `*.yaml` in this folder and prints one line per map: how
many checks ran and how many failed. Any map that fails a check, or cannot be
rendered at all, is listed in full under the table. It exits with 1 if any map
has a problem.

This writes two files next to the YAML:

- `<name>.gm.svg` has everything, plus a panel with the check results.
- `<name>.handout.svg` leaves out anything tagged `layer: gm`, so it can be
  shown to the players.

**The YAML is the source.** The SVGs are derived. Edit the YAML and re-run;
never edit an SVG by hand. Obsidian shows the SVGs inline.

## What the checks do

- **Geometry:** rooms do not overlap, each door sits on the wall between
  the two rooms it joins, and each marker stands inside a room.
- **Claims:** each number the prose states is measured on the drawing, for
  example *"~15 m from the stair to door 1"*. The `claims:` list in the YAML
  quotes the prose and gives the expected value.

The script exits with 1 if any check fails, but it still writes the SVGs. A
failed check is printed on the GM drawing, so it cannot hide.

To test that the checks work, break the YAML on purpose: move a door off its
wall, or make two rooms overlap. Both are caught.

## Provenance

Every element has a `src`, and its label colour shows it:

| `src` | meaning |
|---|---|
| `printed` | printed in a V5 book |
| `chronicle` | already in the chronicle's text before the plan was drawn (`floor-plans.md` marks these `[printed]`) |
| `decided` | Matheus's call, recorded in the chronicle |
| `invented` | invented in `places/floor-plans.md` |
| `derived` | follows from the plan by geometry |
| `played` | happened at the table, from a session record or raw log |
| `placed` | a position chosen for the drawing; the prose does not say |

`placed` matters. It marks where the drawing made a choice the text never
made, so nobody later reads it as a fact.

## Maps

| Map | Source text |
|---|---|
| [`squat-sub-basement`](squat-sub-basement.yaml) | `places/floor-plans.md`, "The Squat's sub-basement" |
| [`squat-floors`](squat-floors.yaml) | `places/floor-plans.md`, "The Squat's floor plans" §§1-4 |
| [`parlour`](parlour.yaml) | `places/floor-plans.md`, "The Tattoo Parlour", and *The Back Room* for session 2 |
| [`cellphone-shop`](cellphone-shop.yaml) | "The Cellphone Shop / the Shark's 'Office'". Same coordinates as the parlour, and checked against it |
| [`church`](church.yaml) | "The Storefront Church", and *The Tuesday Meal*. Same coordinates as the parlour |
| [`nightclub`](nightclub.yaml) | "The Nightclub", `place.nightclub.md`, and *Make Me Like You* |
| [`foundry-site`](foundry-site.yaml) | `places/floor-plans.md`, "The Foundry", plus the session 1 record, the day between and session 2 prep for the police |
| [`district`](district.yaml) | `places/floor-plans.md`, "Where you wake up" and its corrections, and the distances table. Same coordinates as the parlour, and checked against six other plans |
| [`parlour-flats`](parlour-flats.yaml), [`cellphone-shop-flats`](cellphone-shop-flats.yaml), [`church-flats`](church-flats.yaml) | The second and third floors. The text says only "flats above", so every room is placed. Each is checked against its ground plan |
| [`nightclub-upper`](nightclub-upper.yaml) | The mezzanine (`place.nightclub.md`) and the roof. Checked against the club's ground plan |
| [`gas-station`](gas-station.yaml), [`dive-bar`](dive-bar.yaml), [`park`](park.yaml), [`chemical-plant`](chemical-plant.yaml) | The four new places in blocks 4, 6, 2 and 3: each one's `places/place.*.md`. Same coordinates as the district map, and checked against it |
| [`old-folks-home`](old-folks-home.yaml) | Block 1, three storeys: `places/place.old-folks-home.md`. Checked against the district map, including its forty beds |

## Site plans

A site is drawn the same way at a smaller scale, set by the view's `scale`
(pixels per metre) and `grid` (metres). Extra pieces for sites:

- A room with `container: true` holds other rooms, so it is left out of the
  overlap check. `sides:` draws each side as `fence` or `wall`.
- `areas:` are circles, such as `light` around a lamp.
- `paths:` are lines: `tape`, `police` (a walk), `patrol` (a car's route),
  `route`, `tunnel` and `sound`.
- `panel:` is text beside the drawing, for what the night is. A line can be
  `layer: gm`.
- Markers outside every room (a car on the street) need `outside: true`.
- Claims `area` and `inside` check a size in m² and that a point lies in a room.
- `auto_legend: true` lists only the provenance colours the map uses.

## The block around the alley cross

`parlour`, `cellphone-shop` and `church` share one set of coordinates, north
up, with the vertical arm of the alley at x = 7.8 to 11.8 and the horizontal arm
at y = -5 to -0.6. A single-plan spec can name another as `reference:`, and
then its claims can measure against that plan's items as `parlour:rick`. That
is how the shop checks that Rick is in the same place on both plans.

More checks: `adjacent` (two rooms share a wall), `door_between` (a door
joins two rooms, or a room and `outside`), `count` (how many markers of one
symbol stand in a room), and `on_wall` with `negate: true`.

## A building with several floors

A spec can have `levels:` instead of one plan. Walls listed under `common:`
appear on every level, because load-bearing walls stack. A level gives only
what differs: room names, notes, markers, and any extra rooms or doors. An
item with the same id as a common one overrides just the fields it names.

`reference:` loads another spec, so claims can compare floors with it. Items
are then named `level:id`, for example `second:front` or
`basement:boiler-house`. Cross-floor measures:

- `covers`: how much of one room lies under another, in plan.
- `same_rect`: a stair (or room) is in the same place on two plans.
- `on_wall`: a room touches the front, back, left or right wall.

A note can be `{text: ..., layer: gm}`, so a single line is hidden in the
handout while the room stays.

## The district, and several references

`district.yaml` draws the block around the alley cross and the Foundry in
the parlour's coordinates. It checks itself against six other plans, so
`reference:` can be a list. Each entry can take an `offset: [dx, dy]`, which
moves that plan into this one's coordinates:

```yaml
reference:
  - { file: parlour.yaml, as: parlour }
  - { file: squat-floors.yaml, as: floors, offset: [0, -26.6] }
  - { file: foundry-site.yaml, as: foundry, offset: [-96.2, 36.6] }
```

Each referenced plan's `footprint` is available as a room called
`as:footprint`, so `same_rect` can check that a building sits where its own
plan puts it. For a plan with `levels:`, the `common:` items are used.

More pieces, for a map with two views of very different scales:

- Any item can have `views: [block]`, and is then drawn only in those views.
- `label_at` can be one point, or a map from view id to point. A view the
  map leaves out gets the default position.
- Zones can have `label_at` too, and a `style` of `slope`, `cut` or `open`
  (a dashed outline for "not drawn").
- Marker `symbol: label` draws only the label.
- Claim `path_length` measures a path along its points, with `at_least` or
  `at_most`. Claims can also name zones, for example `inside` a street.

## PNGs, one per storey

```
python chronicle/maps/export_png.py            GM versions, into chronicle/render/
python chronicle/maps/export_png.py --handout  player versions, into chronicle/render/handout/
```

This checks every spec, then writes one PNG per storey of each building, plus
the Foundry and the district: 25 maps. A spec with `levels:` gives one PNG per
level. The PNGs are screenshots of the SVGs taken by headless Microsoft Edge at
twice the drawing's size (set `EDGE_PATH` if Edge is elsewhere). They are
derived, like the SVGs: edit the YAML and run it again. The list of maps is
`MAPS` at the top of the script.

A levels spec can set `auto_legend: true` (the legend lists only the
provenance colours it uses), `checks_title`, and `handout_subtitle`.

