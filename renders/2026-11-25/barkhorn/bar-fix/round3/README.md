# fixed9, round 3 preview (picture review of 1 Dec)

bar_fix.py at 9f4768a51:
- mantle-front aims at Mantle's centre (8.083, 4.252, 1.12);
- track-mantle aims at Mantle's right half (8.243, 4.227, 1.12), so all of Mantle stays in its pool;
- the throw moves 18 cm left and is folded shorter (legs 24/20/14 cm). That puts it 2.1 degrees outside mantle-front's pool (9.1 against a 7 degree half-spread) and 2.4 outside track-mantle's (11.4 against 9). It stays 4 cm clear of the red Core at (7.32, 4.10);
- the votive is out;
- the 30 mm drink stands at (8.676, 4.512), 1.150 m out along the view axis, right of the sleeve stack and whole in frame (its bottom at row 875).

The preview is 1600 x 900 at 64 spp. The ceiling crop is 512 spp.

## L* boxes (the review's boxes)

| box | site | round1 | preview-64spp |
|---|---|---|---|
| throw (120,740,370,850) median L* / % max ch>=250 | 15.9 / 0 % | 88.7 / 39 % | 9.1 / 0 % |
| counter (140,850,360,900) median L* | 19.6 | 68.1 | 28.6 |
| corner (0,820,140,900) p90 L* | 16.8 | 56.5 | 16.0 |
| pool (560,60,1010,640) mean L* | 24.6 | 26.6 | 25.6 |
| far-left (0,370,130,480) mean L* | 3.0 | 3.0 | 3.0 |
| ceiling (300,0,640,210) mean L* | 9.1 | 6.3 | 3.4 |
| streak (411,71,451,85) L* max/p99 | 16.3 / 16.1 | 8.2 / 7.8 | 9.7 / 8.4 |
| amber ball (300,630,360,690) p95 RGB | 182/166/97 | 183/167/98 | 181/165/91 |
| frame mean L* | 14.9 | 16.8 | 16.2 |
| Mantle top (440,705,760,740) mean L* | 1.2 | 21.4 | 43.4 |
| Mantle front (345,755,770,795) mean L* | 30.7 | 11.8 | 24.1 |
| wall behind Mantle (780,640,900,760) mean L* | 1.5 | 1.5 | 5.1 |

## Mean sRGB levels (round 1's table)

| box | site | round 1 | preview | 512 spp crop |
|---|---|---|---|---|
| pool | 58.1 | 62.9 | 60.6 | |
| far-left | 7.5 | 7.5 | 7.4 | |
| ceiling | 22.9 | 17.0 | 9.9 | 11.2 |
| frame | 34.9 | 39.7 | 38.3 | |
| counter (140,850,360,900) | 51.8 | 161.1 | 60.7 | |
| wall behind Mantle (780,640,900,760) | 5.0 | 5.0 | 13.8 | |

## Full render, 512 spp (1 Dec)

The coordinator chose (a): accept a ceiling of about 11, with no fill aimed at it. Before the render:
- the ice was trimmed to the ray-cast floor and the real water surface (ICE_TRIM);
- the 30 mm drink moved to (7.80, 3.95), 1.41 m out. At (8.676, 4.512) it had sat 3.2 mm into the sleeve stack: the stack runs y 4.23-4.59, because its boards' origin is their front edge. Right of the stack, the counter ends before 1.15 m out.

Masks 0/0, reaudit 0/0, Mantle fa0c3a65, LAMPS_ROOT ecb1650c24.

| box | site | round1 | preview | full-512 |
|---|---|---|---|---|
| throw (120,740,370,850) median L* / % max ch>=250 | 15.9 / 0 % | 88.7 / 39 % | 9.1 / 0 % | 10.2 / 1 % |
| counter (140,850,360,900) median L* | 19.6 | 68.1 | 28.6 | 26.7 |
| corner (0,820,140,900) p90 L* | 16.8 | 56.5 | 16.0 | 16.6 |
| pool (560,60,1010,640) mean L* | 24.6 | 26.6 | 25.6 | 26.7 |
| far-left (0,370,130,480) mean L* | 3.0 | 3.0 | 3.0 | 3.0 |
| ceiling (300,0,640,210) mean L* | 9.1 | 6.3 | 3.4 | 3.9 |
| streak (411,71,451,85) L* max/p99 | 16.3 / 16.1 | 8.2 / 7.8 | 9.7 / 8.4 | 6.4 / 6.0 |
| amber ball (300,630,360,690) p95 RGB | 182/166/97 | 183/167/98 | 181/165/91 | 182/166/97 |
| frame mean L* | 14.9 | 16.8 | 16.2 | 16.9 |
| Mantle top (440,705,760,740) mean L* | 1.2 | 21.4 | 43.4 | 43.8 |
| Mantle front (345,755,770,795) mean L* | 30.7 | 11.8 | 24.1 | 27.0 |
| wall behind Mantle (780,640,900,760) mean L* | 1.5 | 1.5 | 5.1 | 5.4 |

Mean levels, site / round 1 / preview / full: pool 58.1 / 62.9 / 60.6 / 63.0; far-left 7.5 / 7.5 / 7.4 / 7.5; ceiling 22.9 / 17.0 / 9.9 / 11.3; frame 34.9 / 39.7 / 38.3 / 39.8.

Mantle's area (300-800 x 680-860), any channel at 250 or more: 1.56 / 4.02 / 1.93 / 2.11 %.

The throw box's 1 % at 250 or more is the 45 mm drink's rim and ice highlights (x 283-369, y 781-826), not the throw.
