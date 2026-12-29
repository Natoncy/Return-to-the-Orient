# Portraits and logos: where they are set, picker and tiles

Where a tier's, trader's or player's portrait comes from, how portraits and logos become selectable in any mod, and what a picker tile looks like. Changing or converting the 3D model: [portrait-models.md](portrait-models.md).

## Where portraits are set

- A population level has **no portrait field**. The portrait comes from the participant's Profile (`Profile/Portrait`). A new tier with its own face needs its own participant (used for the residence and for "at work") with a copy of a vanilla resident profile.
- `ProfilePicture` is the flat 2D picture beside it.
- A Portrait asset names one `.cfg` below `data/graphics/portraits/`. A copy keeps the vanilla cameras. Drop the DLC dependency only if the assets it uses are base game.

## Making a portrait or logo selectable

- The avatars in the new-game screen are exactly the `<Item><Portrait>GUID</Portrait></Item>` entries of **CreateGameScene, GUID 500769**, path `Values/CreateGameScene/Portraits`.
  Defining a `Portrait` asset, or pointing an NPC `Profile` at it, does nothing for player selection.
- The coat-of-arms picker works the same way: sibling list `Values/CreateGameScene/Logos` with `<Item><Logo>GUID</Logo></Item>`. Logo files: [player-logos.md](player-logos.md).
- `AlternativePortraitList` in the same asset stops at the base-game portraits. Vanilla adds no DLC portraits there, so put mod portraits into `Portraits` only.
- **Trap: the portrait is greyed out forever, without a log warning.** Vanilla DLC portraits carry `DefaultLockedState 1` + `DLCDependency` + `VisibleWhenLocked 1`. If you copy that block and drop the DLCDependency, nothing can ever unlock it.
  Use a plain `<Locked />` (the template defaults to unlocked) plus the list entry.
- The vanilla Enbesa resident portrait 114620, a good clone source, is in the list with an empty `<Portrait />`, so no camera config is needed.
- Order-independent insertion: three `AllowNoMatch` ModOps per entry (after the last earlier entry, else before the first later one, else at the end), each guarded by "not yet in the list".
- A shared mod per portrait works well: it holds the Portrait asset with `<Locked />`, the model, the tile and the list entry, and works alone and with others in any load order.
- Leave out `PortraitName` if the text lives in another mod.

## The picker tile

- `IconFilename` is the tile: 256 px RGBA head-and-shoulder render with alpha, `data/ui/2kimages/main/profiles/portrait_<id>`. The 128 px resident icons are too small. The same tile serves as ProfilePicture.
- Head turned slightly to the right (yaw 12 degrees) like the other tiles, and the same head size: eyes to chin about 56 px. Head icons cut from the tile need their crop changed with it ([goods-and-population-icons.md](goods-and-population-icons.md)).
- Tile renders need alpha testing, like the game.
- Some busts are modelled turned (Anno 1404's Lord Northburg -34°, the Sick Emperor +28°), so their tiles look another way. Turn only the tile camera. An eye-line estimate fell 20° short for the Lord because of his head tilt (40° by eye is right), and his bind pose has the eyeballs turned aside, so use the neutral-idle eye rotation.
- A dark face disappears on the session map. A soft spotlight on the face in the tile render (0.7 for dark skin, 0.5 for light) fixes that.
