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
