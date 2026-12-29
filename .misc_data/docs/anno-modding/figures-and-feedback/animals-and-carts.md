# Animals in front of carts: scale and animation rules

What to know before you swap the animal of a cart or wagon. True for any Anno 1800 mod; the finished Orient numbers are in [orient-camels-and-carts.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/feedback-units-and-audio/orient-camels-and-carts.md).

- **`DISTANCESCALE_TRANSFORM` scales a MODEL about its own origin; its Position does not scale** (inferred from two in-game screenshots). Vanilla cart, cargo and driver have it (2.0 far → 1.3 close), the animal slot does not. An animal placed in a ×1 preview therefore ends up too small and too far back in game. With a varying
  scale no fixed position can follow, so pin the scale to a constant (`ScaleStart` = `ScaleEnd`) and place the animal for that. Vanilla carts are ×1.3 at close zoom.
  The same 2.0 → 1.3 range is applied to whole figures by folder, see "Size" in [own-figures.md](own-figures.md).
- **cfg ANIMATION `Scale` is a time scale:** track EndTime = natural length × Scale. Donkey walk 1.2 s, dromedary walk 1.6 s, dromedary idle 2.08 s. Keep the track an exact divisor of the sequence length.
- Ground speed per frame at 24 fps in raw units: donkey 0.0143; dromedary front feet 0.0072, hind feet 0.009. If it does not match the vehicle, the feet slide. The Enbesa ox wagon moves at about 0.49 units/s (measured from the ox's feet).
- The dromedary rig has a rotated `Dummy_camel_LOD2` root, and its anims key `Bip01` in model space. In Blender/glTF it lies on its side unless you set the Dummy rotation to identity. Then the feet land at z ≈ 0. Raw height 0.40, facing +x.
- An ox's horns can be separate bone-linked models. Remove them with the ox.
- Enlarge the bounding boxes in `.cfg` **and** `.ifo` when the animal gets taller.
- Harness and shafts are part of the cart mesh. Moving vertices in place in the `.rdm` (no pointer changes) is enough to fit them. Transform normals with the inverse-transpose Jacobian. Measure the animal's envelope over the whole walk cycle, not in one pose.

## Preview tips

- rdm4 glTF export + Blender, with cfg-space position and quaternion per model.
- Blender 3.5 in background mode: EEVEE crashes silently on animated skinned meshes; use Cycles on the CPU.
- Pass absolute Windows output paths, otherwise Blender writes to the drive root.
- Blender's bundled numpy is a handy image-processing host.
