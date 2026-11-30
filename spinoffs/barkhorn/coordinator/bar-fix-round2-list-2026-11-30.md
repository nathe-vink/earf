# Bar fix, round 2 (BF-2 to BF-7), 30 Nov 2026

From the picture review of the five bar-fix frames (wf_0c60d52f-6cc: a look-and-crops critic and a support-and-physics critic, each with a skeptic; kept as coordinator/bar-fix-picture-review-2026-11-25.json). Where a skeptic overruled its critic, this list takes the skeptic's view. The draft of 25 Nov was checked for accuracy against the review, the code and the shot files at r33 4ff85a4ce0 (wf_c47a6259-32e; its eleven corrections are in). Its completeness lens was stopped by the usage limit, so I did that pass by hand against the review: every confirmed finding and every "missed" item is either below or under "Accepted as they are". Positions are scene meters; pixels are each frame's own (bar-hero 3200 x 1800, the portrait 2400 x 3000, fixed9 1600 x 900, mantle-bar 2400 x 1600). Line numbers are at 4ff85a4ce0.

## Where things stand
- The five frames at r33 4ff85a4ce0 (bar-hero with BF-1's strip) are live since 25 Nov 15:49 (main 93ce6c773d, C6i-7), as a stopgap. Each was better than the picture it replaced, and Mantle rests on the flat top in the phone hero, fixed9 and mantle-bar.
- Round 2 fixes what the review found. Nothing in it is blocking, but several items show at 1:1, and tropos-bar is shown at 1:1.
- bar-pendants is not re-rendered. Its shot file still takes the rule (BF-2).

## BF-2 The pulled-out sleeves: one placement rule (the root cause)
bar_fix.pulled_sleeves seats each pulled-out sleeve at its old turn, with only its front corner 5 cm past the shelf's lip and "the rest among the records". In a filled cell, the back of the sleeve then passes through whatever the cell holds. support.md's "the back leaning on the records" is not true for these sleeves: the "lean" is an overlap, not contact.

The cases:
- (a) cover-14, the triangle sleeve, in the phone hero and fixed9, at (6.5315, 5.8036, 2.2805), rz 58. It passes through the solid 7-inch box that record_wall builds in cell (8, 3) ('other' #4, kind 'seven': x 6.4345-6.6245, y 5.76-5.99, z 2.2802-2.4402). Its bottom edge enters the box front at x 6.504, so 66 % of its width is inside the box below z 2.44. The box's front face cuts the triangle print with a hard vertical line: portrait px about 567-573, fixed9 px about 708-711. It is small and dark in the phone hero at site size; in tropos-bar it is clear at 1:1. The same sleeve and box are in the mantle-bar and bar-pendants shot files, out of frame.
- (b) cover-10, the ring sleeve, in bar-hero at rz -25, at (9.35, 5.7366, 1.9205) in cell (16, 2), which holds LPs. Its bottom edge (9.207, 5.803) to (9.493, 5.670) crosses the LP fronts (y 5.735) at x 9.353, so 51 % of its width is behind them. Records stand over the left half of the rings, and one proud record crosses the rings with ring showing on both sides of it (px about 2915). My 14:32 note of 25 Nov, "seated among the records ... real", was wrong.
- (c) cover-14 in bar-hero, on shelf 1 in cell (8, 1), at (6.5315, 5.8036, 1.5605), rz 58. That cell holds LPs, and 76 % of the sleeve's width is inside the LP row. Only its front part shows, a gray strip at px about 1348-1383 x 886-1055, just left of the red Hemisphere shade, with LP spines continuing where the rest of the sleeve should be.
- (d) cover-03 runs into the books at the back of cell (2, 1), in all five shot files. The cell's divider hides it in fixed9 and bar-hero; its back end lands in the portrait's left 10 px, behind the divider; it is out of frame elsewhere.
- (e) cover-10 at rz -64 in cell (17, 2), a records cell, in the portrait, fixed9, mantle-bar and bar-pendants shot files, at (9.614, 5.8116, 1.9205). Its bottom edge (9.683, 5.670) to (9.545, 5.953) crosses the record fronts at 23 % of its width, so 77 % of it is behind them. It is out of frame in all four.

The rule, for every pulled-out sleeve in all five shot files: no part of the sleeve is inside another object. It stands in front of its cell's contents, with its bottom edge on the shelf and its back resting on them (a record-shop face-out), or it slides out parallel to the records.
- Where it fits as written: in (8, 3) there are 4 cm of shelf in front of the 7-inch box (front at y 5.76, record_wall.py:293), and in (2, 1) 12-19 cm in front of the books (fronts at y 5.84-5.91, line 304).
- In the LP cells (16, 2), (8, 1) and (17, 2) it does not fit as written. The LP fronts sit at y 5.728-5.742 against the shelf front at 5.72 (lines 212 and 231), with only 0.8 to 2.2 cm of shelf in front of them, about one record in twenty standing 15-30 mm proud (line 233), and gaps of 0-1.5 mm between records (line 140). A sleeve leaning back 4 deg (bar_fix.py:102) puts its top 0.3-1.7 cm inside the records. So in those cells record_wall must build the cell differently:
  - set the records back, as its own face-out cells do (the sleeve at yf + 0.05, the records from yf + 0.09; lines 323-336);
  - or stand the sleeve nearly upright (under about 2 deg) with no proud record behind it;
  - or slide it out parallel to the records, which needs a gap in the row.
- Re-render only where the sleeve is seen: (a) in the phone hero (BF-7) and fixed9 (BF-5), (b) and (c) in bar-hero. Everywhere else the change goes into the shot file with no new render.
- support.md gives, for each sleeve in each shot file, its smallest distance to every object in its cell (never negative), where its bottom edge rests, and where its back touches.

The ring sleeve's turn: rz -25 was chosen to turn its face to the hero camera (bar_fix.py:104-108); it leaves about two-thirds of the rings in the cell's shade. Seated by the rule, the turn that reads best may differ. Send crops (64 samples, as before) of two or three turns that meet the rule, beside today's; I choose.

## BF-3 Round 36's record label
bar_fix's leftovers remove life-record and life-sleeve but not life-label. A red 10 cm disc (planet_r36.life(), at (5.85, 4.13), z 1.0729-1.0733) now floats 2.9 mm above the counter, with nothing under it. It cannot be seen as floating, and it reads as a coaster: bar-hero px 529-639 x 1530-1557, and a 2-4 px sliver at fixed9's left edge (px 76-118 x 675-679). Add life-label to the remove list in every shot file now. It needs no render of its own: fixed9 carries it in BF-5's full render, and bar-hero only when that region is next rendered for another reason.

## BF-4 fixed9's ice
fixed9's two drinks are living_ext.water_glass, which takes each ice dict's 'position' as the cube's center. bar_fix.drinks() writes the cube's intended bottom there (bar_fix.py:191-195: 'liquid - 0.85 * ICE' for floating ice; 'floor + 4.5 mm' plus 2 mm for the second cube on the floor, the 4.5 mm being its allowance for the tilt). Every cube therefore sits 12 mm lower than meant:
- the 45 mm drink: lowest corners 4.7 and 4.9 mm into the glass floor (4.3 and 4.0 for the eased mesh), tops 7.1 and 3.9 mm below the surface;
- the 30 mm drink: lowest corners 8.8 and 8.5 mm into the 16 mm base (8.4 and 7.6 eased).

Today's 45 mm drink had plausible floating ice. Fix: for water_glass, write each cube's center.
- Floating ice: center = liquid top - 0.85 x 24 mm + 12 mm (85 % under the surface).
- Resting ice: center = floor + the turned cube's half-height, so its lowest corner touches the floor: 13.3 mm at rotate (0, -6, 12), 15.0 mm at (8, -6, -20).
- Do not add half the cube on top of the existing 4.5 mm allowance: that double-counts.

support.md's fixed9 table had no ice rows. Add ice rows (each cube's lowest corner against the floor, its top against the surface) for every frame with drinks. The lane's "each drink's ice floats about 85 % under or rests on the floor" was not true for fixed9.

## BF-5 fixed9: Mantle whole, and its light
(a) Mantle at (8.5, 3.98, 1.071), rz 25, is cut by the frame's bottom edge. Its plinth's front, its feet and the lit Ember deck fall below row 900, and its footprint sits 0.74-1.26 m along the view axis, well in front of the focus (2.16 m, f/2.8), so it is soft. The lower third, a lit counter in the old frame, is now a dark band with a blurred, cut-off turntable in it.

Move Mantle so it is whole in the frame and rests on the flat top, with the camera unchanged. With the engine's camera (level, with lens shift, render.py:168-176), an origin at x 7.9-8.0 and y 3.98 puts the envelope's front-right bottom corner at rows 868-889, with the base and feet 40-60 px above that corner, so Mantle is whole there. That spot is not empty:
- the four-sleeve stack (prop 11: cover-09, 02, 12 and 07, about x 7.82-8.18, y 4.24-4.58) lies inside it;
- the 30 mm drink at (8.31, 4.13) is 0.7 cm inside at x 7.9 and wholly inside at x 8.0;
- the throw (prop 16, at (7.86, 4.03), spanning x 7.50-7.86, y 3.84-4.22) overlaps at x 7.9 and is clear at x 8.0;
- the 45 mm drink at (8.12, 3.99) stands just in front of Mantle's front edge (its rim 4.0 cm clear at x 7.9, 2 mm in at x 8.0).

The stack, the drink and the throw move as needed, each resting and clear of Mantle. Or propose another spot that meets the same terms. Previews first (32 samples), with the support rows.

(b) The light. The darkening (frame mean 40.1 to 34.9) is not only the moved sleeve and Mantle: about 40 % of it comes from bar_fix.mantle() re-aiming track-mantle, mantle-front and mantle-side from their fixed positions (each target moved 0.34 m in y; bar_fix.py:79-82). fixed9 is the only frame with reflective caustics on and filter_glossy 0, on a glossy counter (roughness 0.16), so their mirror reflections moved:
- the record wall's pool (x 560-1010, y 60-640) lost 10 levels;
- a far-left glow (x 0-130, y 370-480) went dark;
- a ceiling patch appeared (+10.6, x 300-640, y 0-210);
- the amber Core ball lost its blow-out (about 205/196/135 to 144/130/34);
- the 22 Nov streak box (411, 71)-(451, 85), accepted at L* max 7.2 / p99 6.8, now reads 16.3 / 16.1.

The new light is honest; my record's attribution of 25 Nov 13:30 was incomplete and is corrected. In the re-render, move the Mantle lights with Mantle, by its whole offset from its old place (8.5, 4.32), so each keeps its old angle to Mantle. track-mantle and mantle-front can move that way and stay out of frame. mantle-side cannot: its camera-visible 20 cm disc would land in the bottom of the frame (rows from 758). Say whether mantle-side is re-aimed from where it is or placed elsewhere out of frame. Then report against the live fixed9 the frame mean, the pool box, the ceiling box, the far-left box, the amber Core ball and the streak box. The streak box must read at or under the old frame's 7.3 / 6.9. If a reflection lands on it, send a crop and options.

(c) BF-2 (a), (d) and (e), BF-3 and BF-4 go in the same render.

## BF-6 mantle-bar: the red disc beside the Core
The now-playing sleeve on its walnut stand stands lit at the Ember Core's shoulder. Its flat red disc (hue about 6 deg, S 0.86, about 235 px across) beside the Core (hue about 5 deg, S 0.75, about 450 px) reads at gallery size (773 px) as a pair of red circles, and the eye goes there rather than to Mantle. In the old frame the same sleeve sat dim behind the tonearm. Turn the stand so less of the disc faces the camera, or move it out of Mantle's key light, keeping it on the counter and clear of Mantle. Mantle's back-right corner is 5.2 cm from the flat top's back edge (3.9 cm for its 470 x 380 envelope), so "behind the tonearm" has little room.

The stand itself, my own addition (the review called it pre-existing and said it reads right): prop 15 is a plain 20 x 5 x 2.2 cm block, and the sleeve (prop 16, cover-00) leans back 14 deg on it with its top about 1.3 cm behind the block's back face, so its weight is behind the edge it stands on. Give the block a groove cut at the lean, or a back for the sleeve to lean on. A front lip alone does not hold a sleeve that leans back.

Preview first, then a region or full render, with the support rows.

## BF-7 The phone hero
BF-2 (a) only: cover-14 out of the 7-inch box, by the rule. A region render around it is enough (box px 542-744 x 898-1055, sleeve px 497-714 x 804-1033), feathered as in BF-1, if the region's light is otherwise unchanged. The rest of the frame stays.

## Accepted as they are (no change)
- The phone hero: the re-aimed track-mantle moves its counter pool to Mantle's front-left, and the Ember Core ball is deeper (about R 191 to 165). Mantle's platter hides the Core's foot at site size. Both are honest and follow Mantle.
- The Ember bowls' extra speckle at 1:1 in bar-pendants (not visible at site size).
- The pendants' shade lip sits a few px lower (the lamps build ecb1650c).
- The lathe glasses have no inner floor: the drink and ice sit inside the glass's solid wall. This is in the old pictures too, and the pictures read right. It stays a known note; no change now.
- The sleeve stack's back corner (cover-12) reaches 4 mm past the counter's outer edge, on the far side and unseen, resting on the stack. In fixed9 the stack moves anyway (BF-5).

## Order and checks
1. bar-hero: BF-2 (b), with the turn crops first, then (c), as region renders. cover-10 lies inside BF-1's strip (x 2752 and up, y 648-1260). cover-14 needs its own region; mind the red Hemisphere shade over it.
2. fixed9: previews of BF-5 (a) with the props moved and the lights placed as in (b), then the full render with BF-2 (a), (d) and (e), BF-3 and BF-4.
3. The phone hero: BF-7.
4. mantle-bar: BF-6.
5. The rule (BF-2) and BF-3's remove list in every shot file, including those not re-rendered.

For each render:
- equipment 0 and hidden 0 from the mask pass, and the cast count from reaudit.py (0/0); no bar-fix job prints a CASTCHECK line, so either have the jobs print it or give reaudit's count;
- the support rows (sleeves, ice, Mantle, props);
- cloud geometry c13931cf, variants c9409ba3, Mantle fa0c3a65, lamps ecb1650c;
- for a region render: the mean, p99 and max inside the region outside the changed object, against the live frame, and an exact match outside the region.

Send the commits with crops of the live frame beside the new one. I review round 2 before anything goes to the site.
