# Rendered maps

One PNG per storey of each building, plus the sites (the Foundry, the park, the chemical plant) and the district. GM
versions here; player versions, without the GM layers, in
[`handout/`](handout/), with the same file names.

**These are derived.** The source is the YAML in [`../maps/`](../maps/README.md).
Edit that, then run:

```
python chronicle/maps/export_png.py
python chronicle/maps/export_png.py --handout
```

| Building | Files |
|---|---|
| The Squat | `squat-0-sub-basement`, `squat-1-ground`, `squat-2-second`, `squat-3-third` |
| Tattoo parlour | `parlour-1-ground`, `parlour-2-second`, `parlour-3-third` |
| Cellphone shop | `cellphone-shop-1-ground`, `cellphone-shop-2-second`, `cellphone-shop-3-third` |
| Storefront church | `church-1-ground`, `church-2-second`, `church-3-third` |
| Nightclub | `nightclub-1-ground`, `nightclub-2-mezzanine`, `nightclub-3-roof` |
| Gas station (block 4) | `gas-station` |
| Dive bar (block 6) | `dive-bar` |
| Old folks' home (block 1) | `old-folks-home-1-ground`, `old-folks-home-2-second`, `old-folks-home-3-third` |
| Park (block 2) | `park` |
| Chemical plant (block 3) | `chemical-plant` |
| The Foundry | `foundry` |
| The whole district | `district` |

The upper floors of the parlour, the shop and the church, and the club's roof,
are drawn by choice: the text does not describe them. Their labels are in the
"placed" colour.
