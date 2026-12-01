# Bar set, round 2 (1 Dec): what each thing stands on, each pulled sleeve, each ice cube

From `render.py --support` and `support-r2/measure.py`, run in the same built scene from each frame's round-2 shot file (bar_fix.py). Support: rays cast straight down from 4 mm over each thing's lowest point; "contact" is the share of its lowest vertices with a top within 5 mm under them. Lamps that hang and the Tropos' inner parts (barkhorn-variants) are left out. Sleeves: the smallest distance from the sleeve's mesh to every mesh in its cell (BVH nearest, both ways). Ice: each cube's lowest vertex against the glass's floor (a ray cast down from it onto the glass's own meshes) and its top against the liquid's real surface (a water glass's flat water top under the meniscus; a lathe drink's top).

## fixed9

| thing | on | gap | contact | footprint | edge margin |
|---|---|---|---|---|---|
| barkhorn-cloud #0 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| barkhorn-cloud #1 | spk-niche-oak | 0.0 mm | 0.84 | 0.99 | - |
| Mantle Strata Ember | counter-zinc | 1.0 mm | 1.00 | 1.00 | 5 cm |
| orange twist | nothing; over prop17-kit-water-top | 40.2 mm | 0.00 | 0.00 | - |
| orange twist | nothing; over prop18-kit-water-top | 55.1 mm | 0.00 | 0.00 | - |
| box (prop4 box) | counter-zinc | 0.0 mm | 1.00 | 0.57 | - |
| asset (prop5 asset) | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| asset (prop6 asset) | wooden_bowl_01 | 0.5 mm | 1.00 | 0.84 | - |
| asset (prop7 asset) | wooden_bowl_01 | 0.5 mm | 0.51 | 0.20 | - |
| asset (prop8 asset) | wooden_bowl_01 | 0.5 mm | 0.26 | 0.11 | - |
| box (prop9 box) | floor, chairs-steel | 1.0 mm | 1.00 | 0.15 | - |
| asset (prop10 asset) | floor | 0.1 mm | 1.00 | 1.00 | 10 cm |
| board cover-09 | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| board cover-02 | prop11-kit-0, counter-zinc | 0.0 mm | 0.75 | 0.29 | - |
| board cover-12 | prop11-kit-1 | 0.1 mm | 0.15 | 0.85 | - |
| board cover-07 | prop11-kit-2, prop11-kit-1 | 0.0 mm | 0.25 | 0.47 | - |
| board cover-03 | records-shelving | 0.2 mm | 1.00 | 1.00 | 8 cm |
| board cover-10 | records-shelving | 0.2 mm | 1.00 | 1.00 | 0 cm |
| board cover-14 | records-shelving | 0.2 mm | 1.00 | 1.00 | 1 cm |
| board matches | counter-zinc | 0.5 mm | 1.00 | 1.00 | 10 cm |
| board newspaper | counter-zinc | 0.5 mm | 1.00 | 1.00 | 1 cm |
| asset (prop13 asset) | floor | -0.4 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #0 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #4 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #6 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 8 cm |
| wool throw | counter-zinc | -0.5 mm | 1.00 | 1.00 | - |
| glass, fill 45 mm, at (8.12, 3.99) | counter-zinc | 0.3 mm | 1.00 | 1.00 | 9 cm |
| glass, fill 30 mm, at (8.42, 4.06) | counter-zinc | 0.3 mm | 1.00 | 1.00 | 8 cm |
| softbox (prop20 softbox) | nothing; over prop21-kit | 146.3 mm | 0.00 | 0.00 | - |
| softbox (prop21 softbox) | prop22-kit | - | 0.00 | 0.00 | - |
| softbox (prop22 softbox) | nothing | - | 0.00 | 0.00 | - |
| softbox (prop23 softbox) | nothing | - | 0.00 | 0.00 | - |
| softbox (prop24 softbox) | nothing | - | 0.00 | 0.00 | - |

BF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell's contents):

| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |
|---|---|---|---|---|---|---|---|
| cover-03 | (2, 1) | 5.817 | 0.24 mm | prop1-kit-other at z 1.853 | 0.49 mm | records-shelving 0.24; prop1-kit-other 0.49; prop1-kit 34.5 | none |
| cover-10 | (17, 2) | 5.7736 | 0.24 mm | prop1-kit at z 2.233 | 0.54 mm | records-shelving 0.24; prop1-kit 0.54 | none |
| cover-14 | (8, 3) | 5.7397 | 0.24 mm | prop1-kit-other at z 2.440 | 0.5 mm | records-shelving 0.24; prop1-kit-other 0.5; prop1-kit 34.5 | none |

BF-4, the ice:

| glass | cube | rule | lowest corner over the floor | top over the surface | share under |
|---|---|---|---|---|---|
| (8.12, 3.99) | prop17-kit-ice0 | floats, 85 % under | 7.09 mm | 3.8 mm | 85 % |
| (8.12, 3.99) | prop17-kit-ice1 | floats, 85 % under | 6.7 mm | 5.7 mm | 80 % |
| (7.8, 3.95) | prop18-kit-ice0 | rests on the floor, 0.3 mm | 0.32 mm | 12.1 mm | 53 % |
| (7.8, 3.95) | prop18-kit-ice1 | rests on the floor, 0.3 mm | 0.3 mm | 14.3 mm | 49 % |

## bar-hero

| thing | on | gap | contact | footprint | edge margin |
|---|---|---|---|---|---|
| barkhorn-cloud #0 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| barkhorn-cloud #1 | spk-niche-oak | 0.0 mm | 0.89 | 0.99 | - |
| Mantle Strata Ember | counter-zinc, prop19-kit-7 | 1.0 mm | 1.00 | 1.00 | - |
| glass at (6.12, 4.04) | counter-zinc | 0.0 mm | 0.65 | 0.67 | - |
| drink (liquid) at (6.12, 4.04) | prop2-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | prop2-kit | 4.0 mm | 0.25 | 0.11 | - |
| ice cube | nothing; over prop2-kit | -4.0 mm | 0.00 | 0.00 | - |
| orange twist | prop2-kit | 0.4 mm | 0.15 | 0.00 | - |
| glass at (6.44, 4.15) | counter-zinc | 0.0 mm | 0.57 | 0.65 | - |
| drink (liquid) at (6.44, 4.15) | prop7-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | nothing; over prop7-kit | -2.3 mm | 0.00 | 0.00 | - |
| ice cube | nothing; over counter-zinc | 16.9 mm | 0.00 | 0.00 | - |
| orange twist | prop7-kit | 0.4 mm | 0.15 | 0.00 | - |
| box (prop12 box) | counter-zinc | 0.0 mm | 1.00 | 0.57 | - |
| asset (prop13 asset) | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| asset (prop14 asset) | wooden_bowl_01 | 0.5 mm | 1.00 | 0.84 | - |
| asset (prop15 asset) | wooden_bowl_01 | 0.5 mm | 0.51 | 0.20 | - |
| asset (prop16 asset) | wooden_bowl_01 | 0.5 mm | 0.26 | 0.11 | - |
| box (prop17 box) | floor, chairs-steel | 1.0 mm | 1.00 | 0.15 | - |
| asset (prop18 asset) | floor | 0.1 mm | 1.00 | 1.00 | 10 cm |
| board cover-09 | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| board cover-02 | prop19-kit-0, counter-zinc | 0.0 mm | 0.75 | 0.28 | - |
| board cover-12 | prop19-kit-1 | 0.1 mm | 0.15 | 0.85 | - |
| board cover-07 | prop19-kit-2, prop19-kit-1 | 0.0 mm | 0.25 | 0.46 | - |
| board cover-03 | records-shelving | 0.2 mm | 1.00 | 1.00 | 8 cm |
| board cover-10 | records-shelving | 0.2 mm | 1.00 | 1.00 | 2 cm |
| board matches | counter-zinc | 0.5 mm | 1.00 | 1.00 | 10 cm |
| board cover-08 | counter-zinc | 0.5 mm | 1.00 | 1.00 | 1 cm |
| asset (prop21 asset) | floor | -0.4 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #0 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #1 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 3 cm |
| lamp lamps #6 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |

BF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell's contents):

| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |
|---|---|---|---|---|---|---|---|
| cover-03 | (2, 1) | 5.817 | 0.24 mm | prop1-kit-other at z 1.853 | 0.49 mm | records-shelving 0.24; prop1-kit-other 0.49; prop1-kit 34.5 | none |
| cover-10 | (16, 2) | 5.7599 | 0.24 mm | prop1-kit at z 2.233 | 0.7 mm | records-shelving 0.24; prop1-kit 0.7 | none |

BF-4, the ice:

| glass | cube | rule | lowest corner over the floor | top over the surface | share under |
|---|---|---|---|---|---|
| (6.12, 4.04) | prop4-kit | floats, 85 % under | 6.52 mm | 3.9 mm | 85 % |
| (6.12, 4.04) | prop5-kit | floats, 85 % under | 6.11 mm | 5.7 mm | 80 % |
| (6.44, 4.15) | prop9-kit | rests on the floor, 0.3 mm | 0.26 mm | 12.6 mm | 51 % |
| (6.44, 4.15) | prop10-kit | rests on the floor, 0.3 mm | 0.31 mm | 14.9 mm | 47 % |

## bar-backbar-portrait

| thing | on | gap | contact | footprint | edge margin |
|---|---|---|---|---|---|
| barkhorn-cloud #0 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| barkhorn-cloud #1 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| Mantle Strata Ember | counter-zinc | 1.0 mm | 1.00 | 1.00 | 6 cm |
| glass at (8.12, 3.99) | counter-zinc | 0.0 mm | 0.63 | 0.73 | - |
| drink (liquid) at (8.12, 3.99) | prop2-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | prop2-kit | 4.0 mm | 0.25 | 0.11 | - |
| ice cube | nothing; over prop2-kit | -4.0 mm | 0.00 | 0.00 | - |
| orange twist | prop2-kit | 0.4 mm | 0.15 | 0.00 | - |
| glass at (8.31, 4.13) | counter-zinc | 0.0 mm | 0.45 | 0.73 | - |
| drink (liquid) at (8.31, 4.13) | prop7-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | nothing; over prop7-kit | -2.3 mm | 0.00 | 0.00 | - |
| ice cube | nothing; over counter-zinc | 16.9 mm | 0.00 | 0.00 | - |
| orange twist | prop7-kit | 0.4 mm | 0.15 | 0.00 | - |
| box (prop12 box) | counter-zinc | 0.0 mm | 1.00 | 0.57 | - |
| asset (prop13 asset) | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| asset (prop14 asset) | wooden_bowl_01 | 0.5 mm | 1.00 | 0.84 | - |
| asset (prop15 asset) | wooden_bowl_01 | 0.5 mm | 0.51 | 0.20 | - |
| asset (prop16 asset) | wooden_bowl_01 | 0.5 mm | 0.26 | 0.11 | - |
| box (prop17 box) | floor, chairs-steel | 1.0 mm | 1.00 | 0.15 | - |
| asset (prop18 asset) | floor | 0.1 mm | 1.00 | 1.00 | 10 cm |
| board cover-09 | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| board cover-02 | prop19-kit-0, counter-zinc | 0.0 mm | 0.75 | 0.35 | - |
| board cover-12 | prop19-kit-1 | 0.1 mm | 0.15 | 0.85 | - |
| board cover-07 | prop19-kit-2, prop19-kit-1 | 0.0 mm | 0.25 | 0.08 | - |
| board cover-03 | records-shelving | 0.2 mm | 1.00 | 1.00 | 8 cm |
| board cover-10 | records-shelving | 0.2 mm | 1.00 | 1.00 | 0 cm |
| board cover-14 | records-shelving | 0.2 mm | 1.00 | 1.00 | 1 cm |
| board matches | counter-zinc | 0.5 mm | 1.00 | 1.00 | 10 cm |
| board newspaper | counter-zinc | 0.5 mm | 1.00 | 1.00 | 1 cm |
| asset (prop21 asset) | floor | -0.4 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #0 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #4 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #8 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 7 cm |
| wool throw | counter-zinc | 0.3 mm | 1.00 | 1.00 | 1 cm |

BF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell's contents):

| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |
|---|---|---|---|---|---|---|---|
| cover-03 | (2, 1) | 5.817 | 0.24 mm | prop1-kit-other at z 1.853 | 0.49 mm | records-shelving 0.24; prop1-kit-other 0.49; prop1-kit 34.5 | none |
| cover-10 | (17, 2) | 5.7736 | 0.24 mm | prop1-kit at z 2.233 | 0.54 mm | records-shelving 0.24; prop1-kit 0.54 | none |
| cover-14 | (8, 3) | 5.7397 | 0.24 mm | prop1-kit-other at z 2.440 | 0.5 mm | records-shelving 0.24; prop1-kit-other 0.5; prop1-kit 34.5 | none |

BF-4, the ice:

| glass | cube | rule | lowest corner over the floor | top over the surface | share under |
|---|---|---|---|---|---|
| (8.12, 3.99) | prop4-kit | floats, 85 % under | 6.52 mm | 3.9 mm | 85 % |
| (8.12, 3.99) | prop5-kit | floats, 85 % under | 6.11 mm | 5.7 mm | 80 % |
| (8.31, 4.13) | prop9-kit | rests on the floor, 0.3 mm | 0.26 mm | 12.6 mm | 51 % |
| (8.31, 4.13) | prop10-kit | rests on the floor, 0.3 mm | 0.31 mm | 14.9 mm | 47 % |

## bar-pendants

| thing | on | gap | contact | footprint | edge margin |
|---|---|---|---|---|---|
| barkhorn-cloud #0 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| barkhorn-cloud #1 | spk-niche-oak | 0.0 mm | 0.89 | 0.99 | - |
| Mantle Strata Ember | counter-zinc | 1.0 mm | 1.00 | 1.00 | 6 cm |
| glass at (6.90, 4.04) | counter-zinc | 0.0 mm | 0.57 | 0.71 | - |
| drink (liquid) at (6.90, 4.04) | prop2-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | prop2-kit | 4.0 mm | 0.25 | 0.11 | - |
| ice cube | nothing; over prop2-kit | -4.0 mm | 0.00 | 0.00 | - |
| orange twist | prop2-kit | 0.4 mm | 0.15 | 0.00 | - |
| glass at (7.09, 4.18) | counter-zinc | 0.0 mm | 0.52 | 0.62 | - |
| drink (liquid) at (7.09, 4.18) | prop7-kit | 0.6 mm | 0.01 | 0.00 | - |
| ice cube | nothing; over prop7-kit | -2.3 mm | 0.00 | 0.00 | - |
| ice cube | nothing; over counter-zinc | 16.9 mm | 0.00 | 0.00 | - |
| orange twist | prop7-kit | 0.4 mm | 0.15 | 0.00 | - |
| box (prop12 box) | counter-zinc | 0.0 mm | 1.00 | 0.48 | - |
| asset (prop13 asset) | prop24-kit-1 | 0.5 mm | 1.00 | 1.00 | 1 cm |
| asset (prop14 asset) | wooden_bowl_01 | 0.5 mm | 1.00 | 0.84 | - |
| asset (prop15 asset) | wooden_bowl_01 | 0.5 mm | 0.51 | 0.20 | - |
| asset (prop16 asset) | wooden_bowl_01 | 0.5 mm | 0.26 | 0.11 | - |
| box (prop17 box) | floor, chairs-steel | 1.0 mm | 1.00 | 0.15 | - |
| asset (prop18 asset) | floor | 0.1 mm | 1.00 | 1.00 | 10 cm |
| board cover-09 | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| board cover-02 | prop19-kit-0, counter-zinc | 0.0 mm | 0.75 | 0.46 | - |
| board cover-12 | prop19-kit-1 | 0.1 mm | 0.15 | 0.85 | - |
| board cover-07 | prop19-kit-2, prop19-kit-1 | 0.0 mm | 0.25 | 0.25 | - |
| board cover-03 | records-shelving | 0.2 mm | 1.00 | 1.00 | 8 cm |
| board cover-10 | records-shelving | 0.2 mm | 1.00 | 1.00 | 0 cm |
| board cover-14 | records-shelving | 0.2 mm | 1.00 | 1.00 | 1 cm |
| asset (prop21 asset) | floor | -0.4 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #1 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 1 cm |
| lamp lamps #5 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 1 cm |
| board newspaper | counter-zinc | 0.5 mm | 1.00 | 1.00 | 0 cm |
| board cover-09 | counter-zinc | 0.5 mm | 1.00 | 1.00 | 1 cm |
| wool throw | counter-zinc | 1.0 mm | 1.00 | 1.00 | 2 cm |

BF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell's contents):

| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |
|---|---|---|---|---|---|---|---|
| cover-03 | (2, 1) | 5.817 | 0.24 mm | prop1-kit-other at z 1.853 | 0.49 mm | records-shelving 0.24; prop1-kit-other 0.49; prop1-kit 34.5 | none |
| cover-10 | (17, 2) | 5.7736 | 0.24 mm | prop1-kit at z 2.233 | 0.54 mm | records-shelving 0.24; prop1-kit 0.54 | none |
| cover-14 | (8, 3) | 5.7397 | 0.24 mm | prop1-kit-other at z 2.440 | 0.5 mm | records-shelving 0.24; prop1-kit-other 0.5; prop1-kit 34.5 | none |

BF-4, the ice:

| glass | cube | rule | lowest corner over the floor | top over the surface | share under |
|---|---|---|---|---|---|
| (6.9, 4.04) | prop4-kit | floats, 85 % under | 6.52 mm | 3.9 mm | 85 % |
| (6.9, 4.04) | prop5-kit | floats, 85 % under | 6.11 mm | 5.7 mm | 80 % |
| (7.09, 4.18) | prop9-kit | rests on the floor, 0.3 mm | 0.26 mm | 12.6 mm | 51 % |
| (7.09, 4.18) | prop10-kit | rests on the floor, 0.3 mm | 0.31 mm | 14.9 mm | 47 % |

## mantle-bar

| thing | on | gap | contact | footprint | edge margin |
|---|---|---|---|---|---|
| barkhorn-cloud #0 | spk-niche-oak | 0.0 mm | 0.82 | 0.99 | - |
| barkhorn-cloud #1 | spk-niche-oak | 0.0 mm | 0.89 | 0.99 | - |
| Mantle Strata Ember | counter-zinc | 1.0 mm | 1.00 | 1.00 | 5 cm |
| box (prop2 box) | counter-zinc | 0.0 mm | 1.00 | 0.57 | - |
| asset (prop3 asset) | counter-zinc | 0.5 mm | 1.00 | 1.00 | - |
| asset (prop4 asset) | wooden_bowl_01 | 0.5 mm | 1.00 | 0.84 | - |
| asset (prop5 asset) | wooden_bowl_01 | 0.5 mm | 0.51 | 0.20 | - |
| asset (prop6 asset) | wooden_bowl_01 | 0.5 mm | 0.26 | 0.11 | - |
| box (prop7 box) | floor, chairs-steel | 1.0 mm | 1.00 | 0.15 | - |
| asset (prop8 asset) | floor | 0.1 mm | 1.00 | 1.00 | 10 cm |
| board cover-03 | records-shelving | 0.2 mm | 1.00 | 1.00 | 8 cm |
| board cover-10 | records-shelving | 0.2 mm | 1.00 | 1.00 | 0 cm |
| board cover-14 | records-shelving | 0.2 mm | 1.00 | 1.00 | 1 cm |
| board matches | counter-zinc | 0.5 mm | 1.00 | 1.00 | 10 cm |
| board newspaper | counter-zinc | 0.5 mm | 1.00 | 1.00 | 1 cm |
| asset (prop11 asset) | floor | -0.4 mm | 1.00 | 1.00 | 10 cm |
| lamp lamps #4 | counter-zinc | 0.2 mm | 1.00 | 1.00 | 10 cm |
| wool throw | counter-zinc | 0.3 mm | 1.00 | 1.00 | 1 cm |
| box (prop15 box) | counter-zinc | 0.5 mm | 1.00 | 1.00 | 2 cm |
| board cover-07 | prop15-kit | -0.0 mm | 1.00 | 0.71 | - |
| box (prop18 box) | prop15-kit | 0.0 mm | 1.00 | 0.91 | - |

BF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell's contents):

| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |
|---|---|---|---|---|---|---|---|
| cover-03 | (2, 1) | 5.817 | 0.24 mm | prop1-kit-other at z 1.853 | 0.49 mm | records-shelving 0.24; prop1-kit-other 0.49; prop1-kit 34.5 | none |
| cover-10 | (17, 2) | 5.7736 | 0.24 mm | prop1-kit at z 2.233 | 0.54 mm | records-shelving 0.24; prop1-kit 0.54 | none |
| cover-14 | (8, 3) | 5.7397 | 0.24 mm | prop1-kit-other at z 2.440 | 0.5 mm | records-shelving 0.24; prop1-kit-other 0.5; prop1-kit 34.5 | none |

The stand sleeve (cover-07): 0.6 mm up and leaned 14.16 degrees, its back on the rail's top-front edge (prop16 above).

