# Light C step 1: the lining shoulder (2026-12-01)

A soft cap in `finish.tone()`, knee 236, peak 252, saturation weight 0.40 to 0.55. It is tested on the eight fronts' re-rendered raws, which give back the committed fronts exactly (MAD 0.000, max 0). The code is in `soft-cap.diff`; it is not committed to `studio/engine/finish.py`, and is waiting for the coordinator's decision.

| tint | lit lining pinned (any channel ≥ 249), today | new | mean change | max change | px changed ≥ 3 | highest channel, today / new | px ≥ 252, today / new |
|---|---|---|---|---|---|---|---|
| Acid | 45.93 % (R 40.9, G 25.4) | 0.03 % | 0.118 | 8 | 33,013 | 255 / 255 | 3,256 / 612 |
| Dust | 90.95 % (R) | 0.74 % | 0.142 | 8 | 45,150 | 255 / 255 | 24,140 / 9,330 |
| Ember | 0.03 % | 0.00 % | 0.007 | 8 | 3,013 | 255 / 255 | 2,454 / 2,134 |
| Fog | 48.17 % (neutral) | 48.17 % | 0.000 | 0 | 0 | 255 / 255 | 244 / 244 |
| Haze | 0.68 % (B) | 0.01 % | 0.022 | 8 | 7,620 | 255 / 255 | 1,373 / 645 |
| Ice | 82.18 % (B) | 0.57 % | 0.119 | 8 | 34,221 | 255 / 255 | 13,002 / 1,690 |
| Poison | 0.00 % | 0.00 % | 0.000 | 8 | 181 | 255 / 255 | 245 / 186 |
| Smoke | 0.01 % | 0.01 % | 0.000 | 0 | 0 | 254 / 254 | 129 / 129 |

The lit lining is the front-panel pixels above their median raw luminance. Values over 251 come from the grain, which is added after the cap in both today's finish and the new one.

- `sheet-k236.jpg`: Dust, Ice, Acid and Fog, today against new, with 300 px crops shown at 200 % (nearest neighbour, so pixel-exact). The crops are the lining, and Fog's brightest whites.
- `edges-ember-haze.jpg`: the window with the most pixels changed by 3 or more, today against new.
- `maps-ember-haze.jpg`: magenta marks every pixel changed by 3 or more.
