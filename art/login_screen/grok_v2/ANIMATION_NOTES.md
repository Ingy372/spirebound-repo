# how the spirebound login screen moves (v2)

all numbers are for 1920×1080. for the 1280×720 copy, multiply speeds and sizes by 0.667. every layer starts at (0,0), uses normal alpha, and stacks in the order below. `manifest.json` has the same info in machine-readable form, and `parallax_demo.mp4` / `.gif` show it running (the clip renders the exact settings in `_build/spec.py`).

wind blows left to right (the banner already hangs that way), so everything that drifts or streams moves **+x**.

`composite.png` is the **peak** picture: rings, bloom and logo glow at full strength, the rocks at their t = 0 spots.

## the shared pulse clock (rings + crown + bloom + logo)
one clock drives all of them, so the glow breathes as a single thing, with the tower top and the title in sync:

`p(t) = (0.5 − 0.5·cos(2π·t / 3000 ms))^1.3`   (0 = dim floor, 1 = peak; peaks at t = 1500 ms, 4500 ms …)

| layer | opacity |
|---|---|
| `10_spire_glow.png` (ten rings + crown crystal) | `0.10 + 0.90·p` |
| `11_spire_bloom.png` (big soft halo) | `p^1.5` (invisible at the floor, heavy at the peak) |
| `sprites/crystal_glow.png` (extra crown flare) | `p`, and scale `1.00 + 0.12·p` around the crystal |
| `20_logo_glow.png` | `0.12 + 0.88·p` |
| `sprites/spark_cyan_*` | spawn as usual, opacity × `(0.3 + 0.7·p)` |

## the rocks orbit the spire (perspective ellipse)
ten rocks, each with its own altitude, radii, phase and period (`manifest.json → orbit.rocks`). per rock:

- `a = phase + 2π·t / period`  (periods are 20-24 s, so one lap takes about 22 s)
- `x = cx + rx·cos(a)`, `y = cy − ry·sin(a)`; `cx = 1432` (the spire axis), `ry/rx` is the same perspective as the rings
- `depth = sin(a)`. **depth > 0 = near side** (upper arc): draw it in front of the tower (`12_rocks_front`). **depth ≤ 0 = far side**: draw it behind the tower (`08_rocks_back`). the switch happens when the rock is at the tower's left or right edge, so nothing visibly pops.
- near rocks get bigger and brighter, far rocks smaller and dimmer: `scale = 1 + 0.20·depth`; `rgb = rgb·(1 − 0.30·dim) + haze·0.20·dim` with `dim = (1 − depth)/2`
- `08_rocks_back.png` and `12_rocks_front.png` are just the t = 0 snapshot. at run time draw the `sprites/rock_01..10.png` instead.

## the heroes' cloth (6-frame seamless loop)
`sprites/hero_cloth_f0..5.png`, each cropped to `hero_box` (`manifest.json → heroes_cloth.box_px`). play them in order at **150 ms per frame** (a 900 ms loop). frame 5 → frame 0 is as smooth as any other step.

- bodies, heads, arms, staffs, shield, bow and boots are **pixel-identical** in all six frames. only the knight's tabard, the archer's tunic, the mage's robe and the healer's robe move
- the waist is pinned and the hem moves most (2.6 to 4.2 px on the 960×540 grid, so 5-8 px at 1920), and it leans toward **+x**, the same direction as the banner
- the four heroes are offset in phase (0, 1, 3, 4 frames), so they don't flap in unison
- `16_heroes.png` is frame 0

## back to front
| z | layer | what it does |
|---|---|---|
| 01 | `01_sky.png` | static. the sun sits top-left |
| 02 | `02_sun_rays.png` | **pulse** opacity 0.75 → 1.0, 7 s sine loop (slow, separate from the tower pulse) |
| 03 | `03_clouds_far_TILE.png` | **drift** +x 6 px/s. seamless at 1920 wide: draw it twice side by side and wrap the offset mod 1920 |
| 3.5 | `sprites/bird_*.png` | **flock** of 5, 4-frame flap at 110 ms, flying +x at 35 px/s through y 150-300. one flock every ~30 s |
| 04 | `04_dragon.png` | **a single still image** of a distant dragon (haze-tinted, original design). no animation. it sits at x 1056-1240, y 200-290, outside the calm zone and clear of the spire and the logo |
| 05 | `05_mountains.png` | static (parallax 0.15 if you add mouse or camera drift) |
| 06 | `06_horizon_haze_TILE.png` | **drift** +x 10 px/s, seamless |
| 07 | `07_plains_river.png` | static (parallax 0.3) |
| 08 | `08_rocks_back.png` | far-side rocks, see the orbit section |
| 09 | `09_spire.png` | static. the hero |
| 10 | `10_spire_glow.png` | rings + crown crystal, shared pulse |
| 11 | `11_spire_bloom.png` | heavy halo, shared pulse |
| 12 | `12_rocks_front.png` | near-side rocks, see the orbit section |
| 12.5 | `sprites/spark_cyan_*.png` | **particles**: about 6/s, spawning at the crystal and along the ring arcs. they rise 18-32 px/s, live 1.8-3 s, fade in over 0.2 s and out over the last 40% |
| 13 | `13_town.png` | static (Hearthgate) |
| 13.5 | `sprites/smoke_puff_0..2.png` | **chimney smoke** from 4 emitters (in manifest). a puff every 0.9 s that rises 10-16 px/s, drifts +x 6 px/s, swaps puff_0 → 1 → 2 as it ages and fades out over 4-6 s |
| 14 | `14_valley_mist_TILE.png` | **drift** +x 16 px/s, seamless. opacity breathes 0.8 → 1.0 every 9 s |
| 15 | `15_foreground.png` | static. the hill, standing stones and road, with the heroes **removed and the hill repainted underneath** |
| 16 | `16_heroes.png` | **cloth loop**, see above |
| 17 | `17_banner_pole.png` | static |
| 18 | `18_banner_cloth.png` | **sway**: per-row horizontal wave `dx = 6 · (y−top)/h · sin(2π t/2.2 s − 0.02·(y−top))`. the top (crossbar) is pinned |
| 18.5 | `sprites/mote_gold_*`, `petal_*`, `leaf_*` | **float**: 40 gold motes in the sunlit left half that drift +x 8 px/s, bob ±6 px and twinkle. 7 petals/leaves cross the foreground at 40-70 px/s with a ±10 px wobble, cycling 4 frames at 150 ms |
| 19 | `19_vignette.png` | static. darkens the edges and the bottom fifth and keeps the version label (bottom-right) readable |
| 20 | `20_logo_glow.png` | pulse, shared clock |
| 21 | `21_logo.png` | static, topmost. the SPIREBOUND title (approved as-is) |

## keep these calm
- the OTClient "Enter Game" window is 280×285 and centred (x 820-1100, y 397-682). nothing busy sits there.
- the dashed **calm zone** in `preview.png` (x 660-1260, y 300-760) is the area i kept quiet. the dragon, logo and rocks all stay outside it.
- the bottom-right corner is where the client version label goes.

## ways to run it in OTClient
- the cheapest version is to swap `background.png` for `composite.png`. that alone is the finished picture.
- OTClient's background module already stacks a `UIParticles` widget (`effect: background-effect`) over the image. point a particle effect at the mote or spark sprites to get "alive" without custom code.
- for the full animation, make each layer its own `UIWidget` with `image-source`, and drive the drift, orbit, pulse and cloth frames from one `cycleEvent` (e.g. 33 ms) using the formulas above. tile layers use two widgets side by side.
- if you only animate a few things, do these first: the shared pulse (rings + bloom + logo glow), the rock orbit, the hero cloth loop, then the cloud drift.
