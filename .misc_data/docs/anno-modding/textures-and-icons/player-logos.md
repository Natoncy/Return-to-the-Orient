# Player logos: files, and showing them on ships, flags and banners

How a selectable logo is shipped, and what a model and its asset need so that the company logo and player colour appear in the world.

## Logo files

- World materials (banners, sails, other in-world objects) load only `<base>_N.dds`. With the PNG alone the logo looks fine
  in the UI and is **blank in the world**. This was seen in game after the DDS had been stripped.
- Large logos are 512 px, small ones 128 px. The art is pure white (L = 255, no chroma); the shape is carried by alpha only.
  The game tints it with the player colour. Coverage is 15-40 % of the canvas.
- Logos need no `Text`/LineID. Vanilla ones have no localized name.
- Vanilla location: `data/ui/2kimages/main/profiles/playerlogos/{large,small}/`. Registration in the new-game screen (CreateGameScene): [portraits-general.md](portraits-general.md).

## Showing the logo on a model

Worked out from the extracted data, not tested at run time.

- Logos are `PlayerLogo` assets (73, for example GUID 92) with `PlayerLogo/DefaultLogo` (large PNG) and `MiniLogo`. The start screen asset (CreateGameScene) lists the selectable `<Logos>`.
- **Asset switches:** `Mesh/SetCompanyLogo` 1 (default in the ship templates). For buildings, ornaments and airships also `Mesh/LogoMode` = `CorporationLogoFromPlayer`; the default is `Disabled`. Buildings set both.
- **Cloth in the `.cfg`:** material with `LOGO_ATLAS_ENABLED` 1, optional `INVERSE_LOGO_COLORING`.
- **Rigid meshes:** the model_decal shader with `TEXTURE_ATLAS_ENABLED` 1.
- **Mesh:** needs a second UV set (vertex format with two T2f). The logo uses that set. Such meshes are usually named `player_logo`.
- **Shader:** the logo is a slice of `cTextureAtlasTex` (texture array, t26). The slice comes from the per-instance constant: cloth `y & 0xff`, model `(y >> 8) & 0xff`. The logo's alpha decides where the player colour is applied.

Step by step for a sail (UV2 placement, tool): [ship-hulls-and-sails.md](../models/ship-hulls-and-sails.md).
