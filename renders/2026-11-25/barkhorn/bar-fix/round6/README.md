# fixed9 round 6 (1 Dec): stopped at the test crops, the diff not local

Every test here is a 64 spp crop of the frame's bottom (x 0-1100, y 650-900). Each is compared with round 4's shot rendered the same way (`crop-ref-round4-64spp.png`), using `m6.py`. The allowed areas are the removed 45 mm glass, the moved 30 mm drink (both down to the frame's foot, for their reflections in the zinc) and the record/plinth. They are boxed in cyan on the diff maps (yellow ΔL* > 3, red > 10).

| crop | what | throw-left box (106,767,222,850) | zinc right (700,820,1000,900) | record (≤ 35) | plinth top | outside allowed, > 3 / > 10 px |
|---|---|---|---|---|---|---|
| ref | round 4 | 1.6 / p95 30 | 16.7 / 40 | 50.7 (512 spp) | 26.5 | |
| A | mantle-side off; track-mantle (8.21, 4.37) at 3.3 | 0.9 / 22 | 22.2 / 46 | 34.1 | 26.7 | 34975 / 9471 |
| B | mantle-side off; track-mantle (8.18, 4.34) at 3.0 | 0.8 / 22 | 19.2 / 42 | 37.2 | 23.5 | 26302 / 7180 |
| C | as B, mantle-side at 2.4 | 8.9 / 49 | 19.2 / 42 | 37.2 | 23.2 | 25996 / 8902 |
| D | track-mantle as round 4, the record split off to a copy at 1.8; the throw split off mantle-side to a copy at 1.6 | 15.8 / 67 | 17.8 / 41 | 32.0 | 26.7 | 24430 / 3540 |
| E | as D, with mantle-side whole and a glass-sized flag (0.088 × 0.09, density 0.8) shading it | 22.6 / 71 | 17.8 / 41 | 32.2 | 26.8 | 19408 / 3756 |
| F | as D, the throw's copy at 0.15 | 13.4 / 60 | 17.8 / 41 | 32.1 | 26.8 | 20233 / 3083 |
| G | as D for the record; mantle-side whole, with a 0.20 × 0.10 solid flag where the glass stood | 8.6 / 56 | 17.8 / 41 | 32.2 | 26.7 | 19359 / 2625 |

Findings:
- **Record and zinc: local.** In D-G the record is split off track-mantle (light linking), the lamp is otherwise as in round 4, and a copy at 1.8 lights the record alone. The record reads about 32, the zinc stays at round 4's level, the plinth top is 26.7, the label has 0 px at 255, and the red glow is unchanged (RGB 38/24/23 against 38/24/23).
- **Mantle-side off (A-C)** changes more than the throw: in bar_fix it also lights the pool, the far left and the amber ball.
- **The throw** is lit mostly by mantle-side's light off the zinc in front of it, not directly. Splitting it off the lamp left it at 13.4 (F). A flag where the glass stood brings it to 8.6 (G), against 1.6 in round 4.
- **A wedge at the frame's bottom-left corner** (about x 0-150, y 750-900, ΔL* 3-10, the largest blob outside the allowed areas at about 11,000 px) appears in every test without the glass, and no flag tried moves it. Its source is not pinned down.
