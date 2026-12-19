# UVs and Texel Density

propgen never asks for UVs. Unless a part sets `fit_uv` (see below), every face is box-projected in world space at a fixed scale, so props need no hand UV work and every prop in a game shows the same texture detail per metre.

## The rule

**1 UV unit = 1 m**, everywhere, on every prop (`UV_METRES_PER_UNIT = 1.0`). A face 2 m wide spans 2.0 in U. There is no per-prop or per-part UV scale, by design: a tileable material is scaled once, in the material, and then looks the same size on a 30 cm bracket and a 6 m beam.

## How a face is projected

For each face, after its part is placed:

1. Take the face's normal.
2. Find the axis it points along most: X, Y or Z. Ties go to the first of X, Y, Z.
3. Project the face's corners onto the plane across that axis:

| Dominant axis | U | V |
|---|---|---|
| +X | y | z |
| −X | −y | z |
| +Y | −x | z |
| −Y | x | z |
| +Z | x | y |
| −Z | x | −y |

4. Divide by `UV_METRES_PER_UNIT`.

The signs keep each projection unmirrored seen from outside, so text-like detail in a texture reads the right way round on every side. On the side faces V is height, so grain, streaks and drips run downwards. The exception is a part with `turn_uv`, set by a builder for a part that lies along X: its projected UVs are turned a quarter turn, still unmirrored, so V runs along the part. The `fence` builder sets it on rails.

Every face has its own UVs (stored per face corner), so there are seams at every edge. Tileable materials hide them; unique painted textures would not, and propgen is not meant for those.

## World space after placement

UVs come from placed positions, so:

- Two parts that line up get continuous UVs across the join.
- A rotated part is projected on the world axes, not its own. A plank rotated 30° gets its texture at a slight angle on the faces that change dominant axis, which reads as natural variation.
- Moving a part changes its UVs (the texture slides), but never their scale.

Round shapes are projected per face too: a cylinder's sides switch between X and Y projection round the ring, which is invisible with noisy tileables.

## Fitted faces (`fit_uv`)

A part with `"fit_uv": true` is not box-projected. Every face gets U from the part's X range and V from its Z range, each scaled to 0–1, and faces that look toward +Y are mirrored in U so the back reads correctly. Use it for a face that shows one image once, such as a sign board; the image is stretched to the part's size, so texel density is the image's.

## Texel density in the engine

The texel density on screen is set by the material: texture resolution ÷ metres per texture repeat. For example, with a 1024 px texture repeating every 2 m, every prop shows 512 texels per metre. A game picks one repeat size per material family and gets consistent detail on every prop.

If a material instead uses world-aligned (triplanar) projection in the engine, the FBX UVs are ignored for that material and the prop can be scaled freely. propgen's UVs and world-aligned projection give the same scale on an unscaled prop.

## Scaling a prop in the engine

Scaling a placed mesh also scales its UVs on screen: a prop scaled 2× shows half the texel density. Keep props at scale 1, or use a world-aligned material for props that are scaled.

## Lightmap UVs

propgen writes one UV layer, `UVMap`. Its UVs overlap and run outside 0 to 1, so they are not usable as lightmap UVs. Engines that bake lightmaps generate their own second channel on import (Unreal does by default); engines with only dynamic lighting need none.
