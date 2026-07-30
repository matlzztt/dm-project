# Generic stat block extraction

Label-cluster detection applied across books with no per-book code.

| Book | Pages | Blocks | Clean | Needs review | Kinds | Body style | Offset |
|---|---|---|---|---|---|---|---|
| Player's Guide | 250 | 138 | 138 | 0 | {'npc': 25, 'power': 106, 'outcome_table': 7} | EBGaramond-Regular 10.7pt | 2 |
| Blood Sigils | 186 | 97 | 97 | 0 | {'npc': 47, 'outcome_table': 3, 'power': 47} | EBGaramond-Regular 10.7pt | 2 |
| Cults of the Blood Gods | 278 | 108 | 108 | 0 | {'npc': 71, 'power': 37} | Cormorant-Regular 10.0pt | 1 |
| VtM Companion | 65 | 2 | 2 | 0 | {'power': 2} | EBGaramond-Regular 10.7pt | 0 |

## Most common fields per book

- **Player's Guide**: `system`×86, `cost`×66, `duration`×56, `dice_pools`×46, `prerequisites`×40, `ingredients`×31, `amalgam`×23, `process`×21
- **Blood Sigils**: `difficulty`×47, `secondary_attributes`×47, `standard_dice_pools`×46, `exceptional_dice_pools`×46, `system`×45, `ingredients`×44, `disciplines`×32, `equipment`×32
- **Cults of the Blood Gods**: `secondary_attributes`×67, `difficulty`×58, `disciplines`×42, `attributes`×37, `skills`×37, `clan`×35, `humanity`×35, `generation`×35
- **VtM Companion**: `amalgam`×2, `system`×2
