# fixed9, round 4 previews (the critic's F1-F3, 1 Dec)

bar_fix.py at 81bcb752b:
- track-mantle: 12 deg spread, irradiance 5.0, aimed just behind the platter at (8.14, 4.30, 1.10);
- mantle-front: off;
- the sleeve stack: out of fixed9;
- the 30 mm drink: at (8.625, 4.48), 3.1 deg outside the beam, 5 cm from the counter's edge, clear of the red Core's ball.

The previews are 1600 x 900 at 64 spp:
- p2: aim (8.20, 4.30), front off;
- p3: as p2, with mantle-front at 4 from z 1.10 aimed at the plinth's front;
- p4: aim (8.14, 4.30), front off. This is the one now in bar_fix.

Crop tests (128 spp) chose the aim and the power:
- with no Mantle lights the vinyl reads 1.1, so the grey disc is the lamps' light;
- mantle-front, even lowered to the plinth's height, adds about 8 L* to the vinyl.

| box | site | round3 | r3-prev64 | r4-p2 | r4-p3 | r4-p4 | target |
|---|---|---|---|---|---|---|---|
| stack box (800,820,1100,895) median L* | 1.7 | 79.3 | 79.3 | 7.9 | 7.9 | 7.3 | <= 50 (or out) |
| Tropos mid yellow (1080,275,1300,345) median L* | 42.4 | 48.8 | 44.8 | 42.5 | 42.5 | 42.2 | as now |
| bottom band (0,680,1600,900) share above the yellow | 9.39 % | 15.71 % | 17.03 % | 5.69 % | 7.16 % | 4.49 % | small glints only |
| bottom band mean L* | 14.1 | 20.4 | 19.6 | 11.1 | 12.3 | 10.6 | <= 17 |
| counter before Mantle (560,845,720,900) median L* | 14.8 | 54.7 | 54.4 | 33.5 | 35.3 | 18.6 | <= 30 |
| vinyl (432,703,666,760) less label, median / p90 | 1.5 / p90 12.9 | 46.0 / p90 76.5 | 45.0 / p90 76.2 | 23.8 / p90 54.6 | 27.5 / p90 61.4 | 27.5 / p90 56.9 | median <= 30 |
| label (500,708,570,728) px at 255 | 0 | 294 | 293 | 0 | 2 | 0 | 0 |
| plinth top (680,735,780,765) median L* | 0.5 | 41.8 | 37.8 | 28.4 | 31.6 | 26.5 | >= 20 |
| throw (120,740,370,850) median L* / % >=250 | 15.9 / 0.0 % | 10.2 / 0.6 % | 9.1 / 0.2 % | 3.9 / 0.0 % | 5.8 / 0.0 % | 4.1 / 0.0 % | ~10 / 0 |
| corner (0,820,140,900) p90 L* | 16.8 | 16.6 | 16.0 | 16.3 | 16.3 | 16.3 | ~16.8 |
| pool level | 58.1 | 63.0 | 60.6 | 55.5 | 59.0 | 55.8 | as now |
| far-left level | 7.5 | 7.5 | 7.4 | 7.4 | 7.4 | 7.4 | as now |
| ceiling level | 22.9 | 11.3 | 9.9 | 8.1 | 8.2 | 8.2 | ~11 |
| streak L* max/p99 | 16.3 / 16.1 | 6.4 / 6.0 | 9.7 / 8.4 | 4.8 / 4.5 | 6.0 / 5.3 | 5.0 / 4.6 | as now |
| amber ball p95 RGB | 182/166/97 | 182/166/97 | 181/165/91 | 178/163/84 | 179/164/87 | 177/163/83 | as now |
| frame mean L* | 14.9 | 16.9 | 16.2 | 13.5 | 14.1 | 13.4 |  |

The throw, the pool, the ceiling, the streak and the amber ball sit below round 3 because mantle-front's spill lit them. With the Mantle lamps tight, the throw reads 4.1 and the pool 55.8.

## Full render (512 spp)

`../fixed9.png`, made from bar_fix at 81bcb752b, with LAMPS_ROOT at ecb1650c24. Masks: 0 px equipment and 0 px hidden; reaudit gives hidden 0 and equipment 0.

| box | site | round3 | r4-p4 | r4 full | target |
|---|---|---|---|---|---|
| stack box median L* | 1.7 | 79.3 | 7.3 | 7.2 | <= 50 (or out) |
| Tropos mid yellow median L* | 42.4 | 48.8 | 42.2 | 46.0 | as now |
| bottom band share above the yellow | 9.39 % | 15.71 % | 4.49 % | 3.28 % | small glints only |
| bottom band mean L* | 14.1 | 20.4 | 10.6 | 11.4 | <= 17 |
| counter before Mantle median L* | 14.8 | 54.7 | 18.6 | 19.5 | <= 30 |
| vinyl less label, median / p90 | 1.5 / 12.9 | 46.0 / 76.5 | 27.5 / 56.9 | 27.8 / 56.7 | median <= 30 |
| label px at 255 | 0 | 294 | 0 | 0 | 0 |
| plinth top median L* | 0.5 | 41.8 | 26.5 | 28.2 | >= 20 |
| throw median L* / % >=250 | 15.9 / 0.0 % | 10.2 / 0.6 % | 4.1 / 0.0 % | 7.5 / 0.2 % | ~10 / 0 |
| throw lit part (100,750,215,812) L* / C* / hue | | 24.8 / 20.8 / 43° | 6.6 / 14.5 / 37° | 21.1 / 20.5 / 43° | terracotta, C* >= ~10 |
| corner p90 L* | 16.8 | 16.6 | 16.3 | 16.6 | ~16.8 |
| pool level | 58.1 | 63.0 | 55.8 | 56.4 | as now |
| far-left level | 7.5 | 7.5 | 7.4 | 7.5 | as now |
| ceiling level | 22.9 | 11.3 | 8.2 | 9.2 | ~11 |
| streak L* max/p99 | 16.3 / 16.1 | 6.4 / 6.0 | 5.0 / 4.6 | 5.5 / 5.1 | as now |
| amber ball p95 RGB | 182/166/97 | 182/166/97 | 177/163/83 | 183/167/98 | as now |
| frame mean L* | 14.9 | 16.9 | 13.4 | 13.9 | |

At 512 spp the throw's lit part keeps round 3's color: C* 20.5 and hue 43°. The 64 spp preview read low on this part. The brightest spot in the 168 × 94 thumbnail is L* 100 at (57,75), about (543,714) in the frame. That is Mantle's label and platter, the same spot as in round 3.

Support: the 30 mm drink at (8.625, 4.48) stands on counter-zinc, with a 0.3 mm gap and a 5 cm margin. Its ice sits 0.32 / 0.30 mm above the glass floor. Mantle reads 1.00 / 1.00, with a 1 mm gap and a 6 cm margin.
