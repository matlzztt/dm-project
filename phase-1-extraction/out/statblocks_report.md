# Generic stat block extraction

Label-cluster detection applied across books with no per-book code.

| Book | Pages | Blocks | Clean | Needs review | Kinds | Body style | Offset |
|---|---|---|---|---|---|---|---|
| Chicago by Night | 357 | 102 | 84 | 18 | {'npc': 95, 'outcome_table': 1, 'power': 6} | Cormorant-Regular 10.0pt | 1 |
| Camarilla | 201 | 2 | 2 | 0 | {'power': 2} | Cormorant-Medium 10.0pt | 1 |
| Anarch | 201 | 0 | 0 | 0 | {} | CormorantGaramond-Medium 10.5pt | 1 |
| Chicago Supplement - Let the Streets Run Red | 252 | 105 | 91 | 14 | {'npc': 100, 'power': 5} | Cormorant-Regular 10.0pt | 1 |
| Chicago Supplement - The Chicago Folios | 177 | 71 | 62 | 9 | {'npc': 59, 'power': 12} | Cormorant-Regular 10.0pt | 1 |
| Gehenna War, the | 162 | 40 | 33 | 7 | {'npc': 24, 'power': 16} | EBGaramond-Regular 10.7pt | 2 |
| Blood-Stained Love | 158 | 14 | 11 | 3 | {'npc': 7, 'power': 7} | EBGaramond-Regular 10.7pt | 2 |

## Most common fields per book

- **Chicago by Night**: `secondary_attributes`×70, `humanity`×64, `blood_potency`×63, `attributes`×63, `skills`×63, `disciplines`×63, `ambition`×60, `sire`×59
- **Camarilla**: `ingredients`×2, `process`×2, `system`×2
- **Anarch**: 
- **Chicago Supplement - Let the Streets Run Red**: `secondary_attributes`×84, `attributes`×59, `skills`×59, `disciplines`×59, `humanity`×50, `blood_potency`×50, `sire`×49, `embraced`×49
- **Chicago Supplement - The Chicago Folios**: `secondary_attributes`×46, `attributes`×42, `skills`×42, `disciplines`×42, `clan`×41, `sire`×41, `embraced`×41, `ambition`×41
- **Gehenna War, the**: `disciplines`×24, `system`×16, `blood_potency`×16, `difficulty`×14, `standard_dice_pools`×14, `secondary_attributes`×14, `exceptional_dice_pools`×14, `clan`×13
- **Blood-Stained Love**: `disciplines`×7, `system`×7, `difficulty`×6, `secondary_attributes`×6, `standard_dice_pools`×5, `exceptional_dice_pools`×5, `cost`×5, `duration`×3
