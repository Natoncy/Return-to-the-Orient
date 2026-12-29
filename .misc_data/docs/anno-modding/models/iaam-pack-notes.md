# The IAAM / SBM pack: what its files really are

Misleading names and kitbash habits of the 1404-format asset pack, for anyone converting from it. What Return to the Orient uses from it: [iaam-assets.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/iaam-assets.md).

- Building sets: `gvdb/orient`, `iaam/okzident`, `iaam/orient`, with German folder names. Meshes are `.GR2`.
- Its own meshes are about 30 times too big and scaled in the cfg, and unwanted parts are hidden with alpha. See [converter.md](converter.md) and [hidden-geometry.md](hidden-geometry.md).
- `hauser/haus_a` is a recolour of the vanilla 1404 nomad houses: byte-identical meshes, same UV layout.
- Nine texture references are dead in the source (night-glow masks, `default_diff`, `default_height.png`). In the first full conversion 182 references stayed unresolved (metal maps, `bobnetdata` defaults, `default_height.png`).

## Names that mislead

List a cfg's rdm names to see what it really is.

| Path in the pack | Contents |
|---|---|
| `speicher/prop`, `o_speicherstadt/speicherturm/prop` | a whole ambassador house |
| `forsthaus/prop` | the forester's house; `sued_forst.cfg` is that house with its yard, not just a tree |
| `reparaturkran/prop`, `prop_var1` | the crane |
| `mauer/prop` | corsair harbour building |
| `goldtiegel`, `stuetze` | the full gold ore smelter |
| `camel_farm/heuhaufen` | granary plus hay bundle; the two `getreidespeicher` are the hay bales (all masked copies of the 1404 crop farm mesh) |
| `herrenhaus` | a 3-storey Indian mansion from Anno 1701 |
| `toepfer` / `topfer` | two different folders; Return to the Orient uses `toepfer` |
| goldwaescher camp | contains `n_fisherman_lod0`, a broken conversion (scrambled triangles) |

- **Whole ambassador houses as roof parts are intended.** The palace parts and the ore smelter place full 1404 ambassador houses (`sultanspalast/haupthaus`: 4 at scale 2 to 2.3, sunk 1.8 m; `erzschmelze`: one at 1.17, sunk 1.4 with its own plaster-panel texture in `maps/maps/`). Their own masked textures leave only roof terrace, cap and cornice. If a full house appears, the wrong (vanilla, unmasked) texture was swapped in.
- **Ground pieces are often kitbashed children**, not part of the main mesh. The harbour tower's stone ring was `busch02` (a planter ring at scale 2) and its gravel plate two `s_footbridge_4x2` turned 90 degrees about z. All three FILE entries were removed.
