# Ship hulls and sails

For any Anno 1800 mod: which parts of a hull hide water, the water line, sails that set and furl, the logo on a sail, asset values of a new ship and turning a downloaded model into one.

## Hull: water cutout

Checked on the vanilla schooner, clipper, frigate, gunboat and small pirate ship. Every hull `.rdm` has 2 MeshInstances and 2 entries in its material table:

| Material | `WATER_CUTOUT_ENABLED` | Parts |
|---|---|---|
| 0 | 1 | Deck, inner bulwarks, rail caps, cabins, masts, rigging. Cargo meshes (schooner load, clipper boxes) are 1 too |
| 1 (named `small_pirate_01_water` on the pirate ship) | 0 | Outer hull skin, keel, rudder: everything that dips into the water |

The two materials differ only in that flag, apart from small emissive changes.

**Splitting a hull with one material:**

1. Sort hull triangles by normal and side, and keel and oars by connected component.
2. Insert 28 bytes into the MeshInstances array and 28 bytes into the material table, and shift the pointers.
3. Undo the change in memory and compare with the original. Check that rdm4-bin reads 2 primitives.
4. Add the second material to the `.cfg`.

Re-exporting from an old single-material `.glb` undoes the split.

## Water line of a ship model

The game's water surface is at about **y -0.5 in ship space** (read off screenshots; the Schooner's wake particles suggested -0.26, which is wrong and makes the hull float). The Schooner's deck is at 0.3, its keel at -0.56. A hull that is open inside needs a material that cuts the water out (the vanilla hull material does it).

## Sails: mesh, setting and furling

- 68-byte vertex: position, normal, tangent, bitangent (3 floats each), uv, **logo uv** (2 floats each), 4 flag bytes. 60 bytes without the logo uv.
- The sail lies in its local x/y plane (z = 0, normal +z), the anchor row on local y = 0 along x, the rest hanging into -y. The `.cfg`'s ORIENTATION_TRANSFORM (quaternion x y z w, v' = q v q*, checked on the Schooner's jib) puts it on the ship.
- Flag byte 0: `0xC0` = anchor row, held; `0x80` = the opposite pinned edge that the engine pulls to the anchor when it shortens the sails of a stopped ship; `0` = free cloth. Byte 3 is `0xFF`.
- Triangles counter-clockwise seen from +z.
- **Choose a straight spar as the anchor.** In the sails of the schooner, clipper, frigate, gunboat and man of war the anchor row is a straight line on local y = 0 (mostly within 0.02, at most about 0.2 off); a curved spar belongs on the `0x80` edge. Anchors are level, sloping (gaffs) or steep (jibs at 50 to 60 degrees); no vanilla ship sail has an upright one.
- The other vertices need not be flat: jibs reach up to 0.33 out of the plane.
- `LocalWindDirection` belongs to the side the normal faces: fore-and-aft sails with the normal to ship +z have 1.570796, to -z mostly -1.570796, square sails (normal along x) 0. If you turn the anchor round, check which way the normal points.
- Idle is condition 512 (sequence 1000), moving is 64 (sequence 2000). The furled roll model fades in at 512; the Schooner's bundles fade 20/5.
- Player colour appears where the dye mask is white. The logo has its own UV set, see below.
- Which way the engine furls was inferred from the files, not seen.

Failures met with a sail on a **diagonal** spar:

| Setup | Result in game |
|---|---|
| anchor `0xC0` on one spar, `0x80` on the other, Gravity 0.1 like the Schooner | the set sail hangs off the spar like a curtain: the `0x80` edge is not held once set |
| both spars `0xC0`, visibility toggled | the sail stays put but only pops on and off, nothing left to furl |
| `0xC0` + `0x80` with cloth Gravity 0, visible in both states | theory: without gravity the released edge keeps its spread; not confirmed in game |
| the same, but anchored on the straight upright mast with `0x80` on the diagonal spar | should furl towards the mast; not confirmed in game |

A downloaded model often hangs its sails beside the spars, which shows as soon as the ship is seen from the front. Take only the shape of the free edges from it and lay the held edges on the centre lines of the spars.

## Sails: player logo

A logo sail needs three things (checked on schooner, clipper, frigate, gunboat, command ship and man of war):

1. **A second `T2f` UV set in the cloth `.rdm`** (descriptor `[4,7,0,2]` twice, stride 68 instead of 60). UV1 is for diffuse and dye, UV2 for the logo. The logo fills 0..1 of UV2, and outside it nothing is drawn. The dye mask and diffuse don't mark the logo. Asset switches and shader: [player-logos.md](../textures-and-icons/player-logos.md).
2. **`LOGO_ATLAS_ENABLED 1`** in the cloth material. Sails without UV2 have 0.
3. **`<Name>player_logo</Name>`** on the cloth. Every vanilla logo sail has this name.

- UV2 is always an exact flat projection onto the sail plane, with v pointing down. The logo is about 1.0–1.9 m wide, 60–85 % of the shorter sail side.
- Which side reads correctly is not consistent in vanilla.
- Anno is left-handed. Seen from the bow, looking along −x, the right side of the screen is +z.

### Tool: `.misc_data/tools/sail_logo` (Return to the Orient repo)

`sail_logo.js` has the commands `list`, `fit`, `preview` and `apply`. Its README is a step-by-step tutorial.

- `apply` inserts UV2 or rewrites it in place, checks the result by undoing it byte for byte, and patches the cfg.
- **The flat preview matched the game exactly** in a test with a square logo, so you can place logos with it.
- It also works on the vanilla schooner sail b02.
- **Rebuilding a sail from a `.glb` without UV2 drops the logo.** Write down the placement numbers and run `apply` again.

By hand: insert the descriptor before the colour descriptor, widen the vertex buffer and shift the pointers behind it (8 on the sail that was done). Cloth meshes from the rdm4 template store the bitangent as type 5 ×3 (12 bytes). That can stay as it is. The general layout is in [rdm-files.md](rdm-files.md).

## Asset values of a new ship

| Value | Vanilla reference |
|---|---|
| ForwardSpeed | the Clipper, 5.5, is the fastest vanilla sailing ship |
| Walking/SessionTransferSpeedFactor | this is the high-seas speed between sessions; vanilla's maximum is 2.0 (Great White) |
| Schooner | 100438 |
| Old World Sailing Shipyard | 1010520, ships in `AssemblyOptions` |

A copied ship must be added to **every ItemEffectTargetPool that lists the donor**, or items and effects skip it (the Schooner is in 7).

## Turning a downloaded model into a ship

- Check the licence before anything else and credit it (for example CC BY); some models are tagged as not to be used with AI tools.
- Decimation erases thin ropes. Rebuild them as 3-sided polylines and drop the hundreds of tiny lashing parts.
- Keep the donor ship's `.cfg` / `.ifo` as the frame: particles, lamps, sinking model, sequences. Remove cargo and collisions that do not fit, move the lamps.
- One material per source material in one `.rdm`: the primitive order is the `.cfg`'s material order.
- Splitting deck from hull skin: see "Hull: water cutout" above.
- To give different faces of one hull another material (deck planks, inner walls), sort faces by the direction of their normal.
