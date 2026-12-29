# player_logos

`python make.py "<mod root>"` draws, from code only (no source pictures):

- `player_logo_orient_crescent`: crescent and star of `icon_session_orient.png` in an eight-pointed star frame
- `player_logo_orient_scale`: balance scale with coins and spice; also the company logo of the trader Karim
- `assets/icon_minimap_trader_orient`: 20 px minimap icon of Karim's harbour, white with a dark rim (the game tints white)

Player logos are pure white with the picture in the alpha channel: large 512 px, small 128 px, each `.png` plus
`_0.._3.dds` BC7. Without the DDS they stay blank on banners and sails.
Assets: logos in `profiles/assets_orient_player_logos.xml` (asset, plus the list in 500769), minimap icon in
`buildings/assets_kontor_karim.xml` (MinimapDot 1404008220, strategic map 1404008221, lists in 500204 and 25121).
