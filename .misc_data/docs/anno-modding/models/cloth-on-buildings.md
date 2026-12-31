# Wind-moved cloth on buildings

The CLOTH config type for banners, flags and awnings, and the cloth `.rdm` vertex with its pin flags. Read from vanilla files; parts marked "not confirmed" were not seen working in game. Ship sails are in [ship-hulls-and-sails.md](ship-hulls-and-sails.md), the player logo on cloth in [player-logos.md](../textures-and-icons/player-logos.md).

Flags and pennants are CLOTH pieces, not mesh, so they fly in the wind.

## CLOTH on a building

Goes directly after `</Models>`:

```xml
<Clothes>
  <Config>
    <ConfigType>CLOTH</ConfigType>
    <Materials>...</Materials>
    <Name/>
    <FileName>..._cloth_lod0.rdm</FileName>
    <UniqueSimulation>0</UniqueSimulation>
    <AllowLocalWind>1</AllowLocalWind>
    <LocalWindDirection>0</LocalWindDirection>
    <WindStrength>0.3</WindStrength>
    <Gravity>0.1</Gravity>
    <LineSize>1</LineSize>
  </Config>
</Clothes>
```

- No Transformer on buildings: the mesh is in building coordinates. Flag props have one.
- Take the cloth out of the static model, otherwise a stiff copy hangs in the same place.
- Material: ShaderID 0, VertexFormat `P3f_N3b,T2f`, `cClothDiffuseTex` / `cClothNormalTex` (the building's own maps work), `cAlphaRef` 0.1, `RIPPLES_ENABLED`, `ADJUST_TO_TERRAIN_HEIGHT` (1 in 50 of 142 vanilla building cloths).
- Values in 649 vanilla CLOTH configs: buildings WindStrength 0.1 / 0.3 / 0.6 / 1.0, Gravity 0.01 / 0.05 / 0.1; flags 0.3 to 0.5 and 0.1. WindStrength 0.3 with Gravity 0.1 is a sensible start (not confirmed in game).

### Banner on a wall

Vanilla wall flags (`props/flags/building_playerlogo_flag/`, `flag_queen.cfg`) are props of their own that a building places as `FILE`. Copy that when a banner hangs close to a wall:

- `<Collisions>` with one `COLLISION` of type `Plane` keeps the cloth out of the wall; the cloth points at it with `<CollisionIndex>0</CollisionIndex>`. The plane faces along its local +y: rotation x -0.7071, w 0.7071 turns it to -z. It lies 0.013 behind the cloth.
- UniqueSimulation 1, AllowLocalWind 0, WindStrength 0.1, Gravity 0.05.
- One sheet of triangles is enough: `cloth.fx` draws both sides and turns the normal of the back. It cuts by diffuse alpha (`cAlphaRef`), so a swallow tail can be painted.
- Vanilla grids are coarse: 3 x 4 vertices for 0.5 x 1.4.

### Cloth .rdm of buildings

- 60-byte vertex: position, normal, tangent, bitangent (3 floats each), uv (2 floats), 4 flag bytes.
- Flags: `ff 00 00 ff` = held, `00 00 ff ff` = free. Vanilla also has `80 ..` on half-held corners.
- Tangent = -dP/du, bitangent = -dP/dv (v down), normal = tangent x bitangent.
- One file can hold several separate pieces. There is only one level of detail, and each piece is simulated: a few hundred pieces make a large file. For ornaments keep to about 12 on one tile, none on dragged pieces.
- A striped flag is one piece with a flag texture cell, so the stripes cannot drift apart.
- Simplest way to write one: take a vanilla cloth file as template and patch header, vertices and indices. References: `residence_colony_tier_01_01_cloth.rdm` (New World residence), `service_colony01_01_cloth_lod0.rdm` (New World market). rdm4 reads the result back.
- Build each piece as a grid, row by row from the held top row. (Another working generator holds the **last** row; what counts are the pin flags of the vertices.)
