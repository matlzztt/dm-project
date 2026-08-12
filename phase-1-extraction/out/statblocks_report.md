# Generic stat block extraction

Label-cluster detection applied across books with no per-book code.

| Book | Pages | Blocks | Clean | Needs review | Kinds | Body style | Offset |
|---|---|---|---|---|---|---|---|
| Player's Guide | 250 | 138 | 138 | 0 | {'npc': 25, 'power': 106, 'outcome_table': 7} | EBGaramond-Regular 10.7pt | 2 |
| Blood Sigils | 186 | 97 | 97 | 0 | {'npc': 47, 'outcome_table': 3, 'power': 47} | EBGaramond-Regular 10.7pt | 2 |
| Cults of the Blood Gods | 278 | 108 | 108 | 0 | {'npc': 71, 'power': 37} | Cormorant-Regular 10.0pt | 1 |
| VtM Companion | 65 | 2 | 2 | 0 | {'power': 2} | EBGaramond-Regular 10.7pt | 0 |
| Chicago by Night | 357 | 106 | 105 | 1 | {'npc': 95, 'outcome_table': 1, 'power': 10} | Cormorant-Regular 10.0pt | 1 |
| Camarilla | 201 | 2 | 2 | 0 | {'power': 2} | Cormorant-Medium 10.0pt | 1 |
| Anarch | 201 | 0 | 0 | 0 | {} | CormorantGaramond-Medium 10.5pt | 1 |
| Chicago Supplement - Let the Streets Run Red | 252 | 105 | 105 | 0 | {'npc': 100, 'power': 5} | Cormorant-Regular 10.0pt | 1 |
| Chicago Supplement - The Chicago Folios | 177 | 71 | 70 | 1 | {'npc': 59, 'power': 12} | Cormorant-Regular 10.0pt | 1 |
| Gehenna War, the | 162 | 48 | 38 | 10 | {'npc': 31, 'power': 17} | EBGaramond-Regular 10.7pt | 2 |
| Blood-Stained Love | 158 | 14 | 14 | 0 | {'npc': 7, 'power': 7} | EBGaramond-Regular 10.7pt | 2 |
| Fall of London | 266 | 77 | 77 | 0 | {'npc': 74, 'power': 3} | Cormorant-Light 10.0pt | 2 |
| In Memoriam | 162 | 60 | 58 | 2 | {'npc': 57, 'power': 3} | EBGaramond-Regular 10.5pt | 2 |

## Most common fields per book

- **Player's Guide**: `system`×86, `cost`×66, `duration`×56, `dice_pools`×46, `prerequisites`×40, `ingredients`×31, `amalgam`×23, `process`×21
- **Blood Sigils**: `difficulty`×47, `secondary_attributes`×47, `standard_dice_pools`×46, `exceptional_dice_pools`×46, `system`×45, `ingredients`×44, `disciplines`×32, `equipment`×32
- **Cults of the Blood Gods**: `secondary_attributes`×67, `difficulty`×58, `disciplines`×42, `attributes`×37, `skills`×37, `clan`×35, `humanity`×35, `generation`×35
- **VtM Companion**: `amalgam`×2, `system`×2
- **Chicago by Night**: `secondary_attributes`×70, `humanity`×64, `blood_potency`×63, `attributes`×63, `skills`×63, `disciplines`×63, `ambition`×60, `sire`×59
- **Camarilla**: `ingredients`×2, `process`×2, `system`×2
- **Anarch**: 
- **Chicago Supplement - Let the Streets Run Red**: `secondary_attributes`×84, `attributes`×59, `skills`×59, `disciplines`×59, `humanity`×50, `blood_potency`×50, `sire`×49, `embraced`×49
- **Chicago Supplement - The Chicago Folios**: `secondary_attributes`×46, `attributes`×42, `skills`×42, `disciplines`×42, `clan`×41, `sire`×41, `embraced`×41, `ambition`×41
- **Gehenna War, the**: `disciplines`×30, `difficulty`×21, `standard_dice_pools`×21, `secondary_attributes`×21, `exceptional_dice_pools`×21, `blood_potency`×19, `system`×17, `clan`×16
- **Blood-Stained Love**: `disciplines`×7, `system`×7, `difficulty`×6, `secondary_attributes`×6, `standard_dice_pools`×5, `exceptional_dice_pools`×5, `cost`×5, `duration`×3
- **Fall of London**: `secondary_attributes`×60, `disciplines`×38, `clan`×37, `blood_potency`×32, `standard_dice_pools`×31, `generation`×31, `exceptional_dice_pools`×30, `attributes`×29
- **In Memoriam**: `standard_dice_pools`×56, `exceptional_dice_pools`×56, `secondary_attributes`×54, `difficulty`×53, `disciplines`×43, `clan`×39, `generation`×39, `humanity`×39
