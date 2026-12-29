# Orient police, fire station and hospital

Dressing (banners, props), baked-in people and colour coding of the three Orient emergency buildings.

## Buildings

All entrances face -z. In the default camera, +x = lower right on screen.

| Service | GUID | cfg (under `data/graphics/`) | Entrance |
|---|---|---|---|
| Police | 1404000375 | `buildings/orient/police/police.cfg` (1404 oriental fort) | gate arch at x 0, z ≈ -3 |
| Fire | 1404000376 | `buildings/orient/emergency_station/s_emergency_station.cfg` | porch door x 0, z -1.75 |
| Hospital | 1404001151 | `1404_import/buildings/native/south/assassins_fortress/s_assassins_fortress.cfg` | door x 0, z -1.95; the only free yard is x 0.75-2.9, z -2.05..-2.95 |

## People: baked in, no .fc

- **Do not add a `.fc` to these buildings.** They showed no units, even with a byte copy of the working `s_mosque.fc` or the vanilla Enbesa `institution_colony02_02.fc`. Tag structure, cfg `MAIN`, `DisableFeedbackArea` and asset properties were all checked and fine. The cause is unknown.
- Giving the `.cfg` and `.ifo` a `SEQUENCE 0` (every vanilla institution has one, the 1404 conversions had none) made the police carriage visible, but still no people.
- Solution, **confirmed in game**: units baked in as FILE wrappers from `data/graphics/units/orient/emergency/`, entries `em_unit_*` (police 8, fire 6, hospital 7). Pattern: [people-in-cfg.md](../anno-modding/figures-and-feedback/people-in-cfg.md). Scale 0.48 for vanilla units, 0.5 for Orient units.
- Units: Police 123780 and Prisoner 131607; Firefighter 123778 (3002 pumping, 3005 repair, 3003/3004 work) and African dog 118199; Doctor 130818 (1001 = paper) and Orient Tier 2 1404002050-2053 (2052 has 1061 lying, 5500 sitting).

Placement relations, copied from the Enbesa hospital:

| Pair | Relation |
|---|---|
| Lying patient on bed | bed + local z 0.05, y 0.13, yaw + 90° |
| Wheelchair rider | chair + 0.156 along +x, y + 0.03 |
| `bench_01` sitters | local (-0.08, ±0.12), yaw + 180° |

## Props

All additions are FILE/PROP entries named `em_*` plus a PROPCONTAINER `em_props`, so a script can remove and re-add them.

- Banners: vanilla `props/flags/flag_police.cfg`, `flag_firestation.cfg`, `flag_hospital.cfg` (1.68 m pole, cloth faces ±z), two at each door. The hospital's are at x -0.72 and 0.36, z -2.65.
- Police: Enbesa police carriage, rear + front cfgs (scale 0.5; the front at rear-local (+0.53, +0.03), yaw -5.9°, horses along +x), `street_lamp_01_03`, bench with prisoners, pots.
- Fire: `horse_drawn_carriage_fire_service.prp`, lamp, pots.
- Hospital: one `hospital_bed_01.cfg`, `wheelchair_01.cfg` (scale 0.6), bench, pots. A second bed next to the door and its patient were removed; the doctor stands at (1.55, -2.5) facing the remaining bed.
- Flickering ambient lights at each door.
- Offline previews cannot pose skinned vehicles and lamps (they look collapsed). Trust the Enbesa offsets.

## Colour coding

Project convention: parts of each building are tinted by service, blue = police, red = fire, green = hospital. Tints work in Lab and keep the luminance detail.

| Service | Colour (Lab L/C/h) | Parts |
|---|---|---|
| Police | 47/42/275° | domes only, not the courtyard doors |
| Fire | 42/56/36° | porch dome over the entrance solid red (whole fan including the ribs, luminance factor 0.35), bay dome, minaret top dome solid red, salmon parapet caps, grey wall bands at the back, top star |
| Hospital | green | dome only; the green on doors and awnings was removed again |

Atlas regions, so you hit the right texels:

- Police big dome: paint its exact mesh UV triangles (40), UV reach r ≈ 145 around (500, 430). A plain circle of r 120 left an orange band at the base.
- Fire minaret top dome: atlas 1500-1571 × 540-733 plus the tip at 80-134 × 824-878.
- Hospital dome: circle (1692.5, 416), r 59 = the dome mesh's full UV reach. An earlier version used r 45, to keep the ribbed drum ring around it (r 47-60) in stone. The circle at (1558, 226) is the drum top.

DDS method: build each level as `original_k + down(edit) - down(original)`, so the original mip detail survives, and copy the original 148-byte DDS header back.
