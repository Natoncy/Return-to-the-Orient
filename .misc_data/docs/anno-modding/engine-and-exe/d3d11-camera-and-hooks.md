# D3D11: camera data and hooking the renderer

Scope: facts for tools that read or change the picture through a `d3d11.dll` proxy (overlays, capture, other cameras). Measured in the running game on DX11, build with PE timestamp 2024-11-11.

## Camera
- All shaders read the camera from `cbCamera` (`shaders/include/constants.fxh`, register b1, 976 bytes).
- Matrices are stored as columns. World up = +Y. View space: x right, y up, z forward. Projection: infinite far plane, near 0.5, depth not reversed.
- The game writes the buffer only when the camera changes. A tool that changes it must write it again every frame.
- While the camera moves there are two writes per frame. The second is the water reflection: mirrored, with an oblique near plane, and its inverse origin uses the unmirrored view.
- Portrait scenes use their own camera (aspect 1.0, fov 0.2254). Tell them apart by the aspect ratio.
- To move the eye by a view-space matrix E: `D = View * E * View^-1`, applied to all view matrices; inverse matrices and the camera position take `D^-1`.
- Objects outside the normal view are culled on the CPU. A wider view needs a larger `Fov` in `data/config/game/camera.xml` (27 presets, vanilla 0.5-0.7). Ship that as a ModOps patch: a mod's `.xml` is always read as a patch. `EdgeScrollingSpeed` is in the same presets.

## Frame structure
- Scene depth is a full-size R32G8X24 depth target. With 4x MSAA it is a multisampled one, and the reflection pass has its own.
- The finished scene is copied to the back buffer with one `CopySubresourceRegion` (source box = full size). The interface is drawn after that. This is the clean point to separate the picture from the HUD.
- Menus with frosted glass copy the back buffer again and blur it. If you redirect the interface into a transparent target, those copies must read a black backdrop, and the blend states need variants that write coverage into alpha.
- Sky has depth 1, a point at infinity. Clamp to 0.999999 before projecting it back.

## Hooking lessons
- The game imports only `D3D11CreateDevice` and `CreateDXGIFactory` / `CreateDXGIFactory1`. The swap chain comes from the factory.
- D3D11 device contexts have a function table **per object**, and the runtime rewrites it. Patched entries get reverted. Wrap the whole context interface (`ID3D11DeviceContext4`) instead. The device's table is static and safe to patch.
- The game creates a second swap chain later, and overlays (Steam) hook the same DXGI entries or give that swap chain a private table copy with your hook inside. Looking up "the original" per table then loops forever in `ResizeBuffers` (black screen or crash at window open).
- Never patch entries that point outside the system modules, and guard against re-entry per thread. The most robust way was a full swap chain wrapper with no table patches.
- Do not keep views of the back buffer. `ResizeBuffers` fails while one exists.
- Use `SwapDeviceContextState` to keep your own drawing away from the game's state.
- A watchdog thread that logs all thread stacks (module + offset) after some seconds without a Present is the quickest way to diagnose hangs.
- Reprojecting one centre image to other viewpoints smears behind edges, because the hidden parts were never drawn. Rendering true images avoids it.
