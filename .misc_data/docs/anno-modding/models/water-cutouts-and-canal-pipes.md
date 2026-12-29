# Water cutouts and canal pipes

For any Anno 1800 mod: hiding ocean water over land below sea level, and the visible pipe or trough between a building and a canal.

## Water cutouts

The ocean is a plane at **Y = 0**. Terrain below 0, such as a dry riverbed, shows it.

- **The cut is a material.** ShaderID 5 with `CUT_OUT_WATER 1` (and `CUT_OUT_TERRAIN 0` to keep the ground) is invisible and only removes water. Trading posts (`kontor_03`, `kontor_04`, the Enbesa nomad kontor), quays, canals and Enbesa irrigation have such a submesh.
- The older `WATER_CUTOUT_ENABLED` on ShaderID 8 materials (ships, the tourism pier) is a visible mesh that also masks water. See [ship-hulls-and-sails.md](ship-hulls-and-sails.md).
- **`<WaterBlocker>` in an `.ifo` only blocks ships.** It pairs with `Blocking/BlockWater` (Ice Floes 100809, CampaignBuildWaterBlocker 101831).
- **No `.prp` prop can cut water.** The prop types are Arctic, Decal, Decal Detail, Grass, Plant, SimplePBR and Terrain, and the PropGrid in an island's rd3d takes only `.prp`. A cutout on an island must be a game object.

### The vanilla cutout plane

VisualObject **1002784 `watercutout_plane`** (`data/graphics/cutout_objects/watercutout_plane.cfg`, a 10×10 plane centred at −0.152/−0.023).

- Vanilla places it in the island's gamedata, `AreaManagerData/<area>/…/GameObject/objects`, at **Y 0**, with `Mesh/Scale` (uniform, 0.38 to 7.4 seen) and `Orientation 0 0 0 1`, without `Direction`.
- The Enbesa island `colony02_m_02` has a vanilla copy (scale 2.36). For the block format, copy the island's 100962 `terrain_cutout_sphere` objects (QuestObject and SoundEmitter blocks).
- Give new objects IDs with a high word that no island uses.
- **Island changes reach new games only.** Repacking an island: [islands-and-maps](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/README.md).
- **Make planes generous.** Planes that covered every height map vertex below 0 still showed sea water at the riverbed edges.
- **Stay off the sea.** Keep each side at least 1 m away from open sea or an uncovered lake, otherwise the plane cuts real water.
- **Check the half-tile height grid, not tile centres,** when you look for dips. A flood fill over tile centres mistook the shore of a sea cove for an inland dip.

### Straight water edges at river mouths

Where a riverbed is connected to the sea, the outer plane's edge shows as a straight water line. Cover it with rocks.

- Export the rock meshes to glTF, render them from above, and search for shifted copies until the plane's edge ±0.25 m is inside rock at y 0.15.
- Require this under all four transform variants (q or q\*, x mirrored or not). The rotation in rd3d is probably the standard q·v·q\*: the q\* variant predicted no gap at a place where a gap was visible in game.
- Test "inside" **per rock**. A crossing-parity test over overlapping rocks cancels out.

## Canal connection: DLC10 pipe

The connector dummies are described in [ifo-files.md](ifo-files.md).

- The mesh is the vanilla DLC10 `basin_building/rdm/pipe_lod0.rdm`. Its local +z points at the connector (z −0.04..0.72).
- Use one stub that always shows, and one copy that shows only when connected and reaches from the blocker edge to the connector tile's centre. The copy has a `COLOR_TRANSFORM` with `Conditions 100663296`, state 67108864 → alpha 1 and `StartInvisible 1`.
- Placement for a connector at (cx, 0, cz) on the −x side:

| Piece | Position | Rotation |
|---|---|---|
| Connect-only copy | (cx+0.729971, 0.016118, cz+0.013965) | y −0.707107, w 0.707107 |
| Stub | (cx+0.570139, 0.016118, cz−0.013965) | y −0.707107, w −0.707107 |

The ±0.014 in z corrects the mesh being off-centre (local x centre −0.013).

## Canal connection: Enbesa wooden trough

The vanilla Enbesa fire station (`institution_colony02_02.cfg`) shows how a consumer takes water:

- One `water_connector_lod0` trough leads to the basin. It is open, and its framed end (local −x) is where the water pours out.
- **A second one stands upright in the canal**, rotated −88° around z, 0.2 from the connector, down to y −0.31. Copy this piece too if the inlet should look like vanilla.

| Part | Condition |
|---|---|
| Wooden trough | 67108864, canal connected |
| Water plane, stream and foam particles | 4096, the building gets water |

A canal that is connected but dry therefore shows the trough without water.

A worked example with a generator is in [orient-canal-outlets-and-riverbeds.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-files/orient-canal-outlets-and-riverbeds.md).
