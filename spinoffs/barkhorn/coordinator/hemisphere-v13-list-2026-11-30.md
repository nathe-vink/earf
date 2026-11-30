# V13 for the Hemisphere top (the pick: A without the lock), 30 Nov 2026

From the V12 check of r32 baa93f1e17 (wf_d7796a50-905: a splice-corner-and-code critic and a mechanics-texts-and-build critic, each with a skeptic; full result `coordinator/hemisphere-top-v12-critics-2026-11-30.json`). The first V12 check was lost to the usage limit and a container restart; this lean re-run verified that run's four unverified splice findings. Where a skeptic overruled or extended its critic, this list takes the skeptic's view. Line numbers are at baa93f1e17.

## Verdict
A without the lock is READY AFTER ONE MORE PASS, all of it inside the canopy and the package texts. Nothing visible changes. No owner question.

- Nothing in V12 makes the lamp unsafe to hang or touch. The worst item, V13-1, is a listing nonconformity on the driver's Class 2 output (24-42 V DC), not a fire or shock risk. It still must be fixed, and the check that should have caught it tested the wrong place.
- What holds:
  - All five packages rebuild at baa93f1e17 with "checks: ok; 0 clash(es)". The BOMs and CSVs are byte-identical to the commit, and the PDF text differs only in the issue date.
  - The weights hold: 1611 / 1712 / 1693 / 1590 g, the canopy 1048 g.
  - top_check holds (wrong turns 9 mm3, the control 111 mm3; the lock 0.00 / 14.2 / 40.5).
  - fixings_check passes, lock on and off.
  - The text_filter changes nothing for products that do not set it.
  - The straps' seat, the cord step and the cut lengths (V12-5, V12-7) hold: a 6.0 cord loses nothing and a 6.5 cord 14.7 %; cutting about 70 above the mark leaves 53 of conductor against seated routes of about 40 and 48.
  - The sleeve at the LED-lead exit meets 5.14.1(c), and its 4.4 bore takes ERP's 18 AWG leads (ESS data sheet section 13).
- The other packages: today's top, A with the lock and B carry the same canopy, so V13-1 to V13-7 apply to all four. Today's top also takes V13-9. A with the lock's held items stay held (For later).

## First: the splice corner, one redraw

**V13-1 The splice entries where WAGO puts them, and a shelf that keeps the conductors off its edges.**
- The CAD draws each 221-412's entries at the housing's mid-height, y 8.9 (EY_ = 8.9, crystal.py:994), at x 2.25 / 8.75 / 15.85 / 22.35. WAGO's K007 end view, scaled on its own 8.2 dimension, puts the throat 0.75 to 4.67 above the base and the openings ±2.82 from the housing's center. WAGO's data sheet photo shows them low, under the lever noses. With the base on the web at y 4.6, the real entries are at about y 7.3 to 7.4 and x 2.7 / 8.3 / 16.3 / 21.9. (WAGO's 3D model was not reached; K007 and the data sheet agree.)
- The notches' back edge is at y 7.4 (crystal.py:1048; callout :1348), so each conductor bears on a cut edge of 1.0 sheet. UL 1598 5.14.1 does not allow that under 1.1 sheet without a 120 deg roll, a 1.2 bushing or glass sleeving. At EY 7.4, all 12 of fixings_check's entry tests hit the shelf on every top (2.262 mm3 for the Ø2.4 rod).
- fixings_check (EY 8.9 at :70) and the section (section_v12.py:74-79, cut at y 8.9) test where the real part has no entry.
- The fix, all of it:
  - (a) Draw the entries at y 7.4 and x 2.7, 8.3, 16.3, 21.9 (crystal.py:994), and move the conductors' runs with them.
  - (b) Make the shelf 1.6 sheet, which takes it out of 5.14.1's under-1.1 list. Cut the notches back to y 5.6, 4.0 wide, centered on the real entries, with their edges broken 0.3 like the window's (crystal.py:1342). A 1.0 shelf notched back that far leaves a 1.0 spine that reaches about 170 MPa at 6 to 17 N pushed down on the splices. At 1.6 it is back to V12's strength (15 to 44 N). A non-metallic shelf would also do.
  - (c) Lower the cord's conductor run to z 24.8, so each wire turns up below the shelf, clear of the notch's back lower corner. V12 as drawn cleared that corner by under 0.1.
  - (d) fixings_check: EY 7.4 with the new x (:70, :80), and a second pass at 7.9.
  - (e) Re-cut the section at y 7.4.
- The critic tried (a), (d) and the notches in a copy, with a 1.0 shelf: fixings_check passes lock on and off, with all 36 room tests clear. Redo it with (b) and (c).
- The hand mock-up (prototype list item 5(b)) confirms the entry height.

**V13-2 The shelf's joint.** "Spot-welded, two welds a side" (crystal.py:1344; part note :1203-1205) cannot be made. Each tab's flat is about 4.0 x 5.0 after its R 1.0. RWMA's low-carbon-steel schedule for a 0.040 in piece asks an electrode face of up to 6.35 and a contacting overlap of 1/2 in, and two welds need spacing. The inside electrode cannot reach between flanges 33.4 apart.
- Call two TIG tacks a side along each tab's vertical edges, made from inside through the channel's open front, before plating. Or widen the tabs to about 10 x 10 and use one Ø2.4 blind rivet per tab.
- Tolerance the tabs' outer faces 33.4 -0.2 / -0.6 so the shelf drops between the flanges, and clamp each tab to its flange for the tack.
- Twisted tabs through slots cannot work on the -x side: that flange's outer face is 1.0 from the tray's inner wall. WAGO's 221-500 carrier is 17.5 x 25.5 x 77.6, far beyond the pocket.
- Correct the callout, the part note and V12.md (a). With V13-1's 1.6 shelf, size the tabs and bends for 1.6.

**V13-3 The LED-lead hole.** The Ø6 hole at (y -54.25, z 32.05) (crystal.py:1000) fills the tray U's 6.0 end gap. It leaves a 0.75 web to the inner wall's end edge in 1.0 sheet, and the cutting cylinder (x -9 to -6) also notches the end wall's end 0.25 deep, which the callout (:1329-1330) does not call. It can be laser cut, but the web is thinner than the sheet.
- Make it Ø5.5 at y -54.0, cut through the inner wall only (x -8 to -7). Its edges are then at -56.75 and -51.25: a 1.25 web, 0.25 inside the end wall's face, and the Ø5.0 sleeve passes with 0.25 a side.
- Or move the driver 1.5 toward +y and keep Ø6 at y -53.5, rechecking the input leads in the +y gap (7 becomes 5.5).
- Update the U's callout and the lead path's y.

**V13-4 The ties.** The drawn tie round both splices (crystal.py:1032-1034) is 78.0 at its mid-line. The row's class, Panduit PLT.6SM-C (components.json:1099), is 71 long and 1.8 wide and closes on bundles up to Ø15, about 47 round. The row's "2.5 wide" contradicts it. The site re-tie is a blind thread: through one 1.3 x 3.0 slot, behind the web, out through the other 28 away. NOTES 3 (5) and the diagram ask for "a new tie", but every tie is fitted at the factory and none ships for the site (UL 1598 5.2.3: the parts needed to complete a luminaire ship together).
- Split the row:
  - The splices' tie: PLT1.5M-C class (142 long, 2.5 x 1.1, bundles to 32). Draw it with its head in front of the levers, where it can be seen and cut.
  - The two loop ties: PLT.6SM-C class (71, 1.8 x 0.8).
- For the site: ship one spare splices' tie in the installation bag and say so in NOTES 3 (5), the diagram and the row. Or use a releasable tie of the same size, released and re-cinched on site with no threading (part number to confirm).
- Check the tie's thickness against the 1.3 slots after forming, or cut the slots 1.5 wide.
- Update weights.py's tie count if a spare ships.

**V13-5 The LED leads' slack.** Each slack loop is tied round both legs and through the lip at z 36.5 to 39 (crystal.py:1001-1012). Below that tie each lead has 38.8 to its entry, which is exactly its seated route. With the ties cinched, as a factory fits them, a splice draws out only about 12 to 15, on a taut lead. The lead also wraps under the lip's lower edge, which has only the general 0.2 break (crystal.py:1264). The loop's 24 to 28 of detour sits above the tie and is usable only if the tie is cut or left loose. NOTES 3 (5) (crystal.py:1823-1824), the splice row (components.json:1054) and the diagram (hemi_wiring.py:57) all credit "about 20".
- Tie each loop's two legs together without cinching them to the lip, so the slack can feed. Or route the loop so the lip tie sits on the entry side of the slack.
- Break the lip's lower edge 0.3, like the window.
- Make the texts say what the hand gets (about 15, or about 20 once the slack can feed), and let prototype item 5(c) confirm it is enough.

**V13-6 Which lever to open.** The four entries in a row are cord, black, cord, red (x 2.25, 8.75, 15.85, 22.35; crystal.py:994, :1003, :1068). The texts say "open each splice's inner lever" and "the outer entries": NOTES 3 (5) (crystal.py:1824), NOTES 8 (:1856), hemi_wiring.py:40 and :58, the driver row (components.json:887) and the splice row (:1054). They are right only if "inner" means nearer the canopy's axis, which nothing says. On splice A, read as the middle of the row, they send the installer to the lever holding the factory black lead. It is Class 2, so this is an installation error, not a shock risk.
- Replace "inner / outer" everywhere with "open the splice's empty lever; the LED lead's lever stays shut", and add a four-lever sketch to the wiring diagram.
- With V13-1's new x, check that the sketch and the CAD agree.

**V13-7 fixings_check sees every tie.** Its lever-box tests leave out the whole 'ties' part (fixings_check.py:81), which joins the two loop ties, which are never cut, with the splices' tie (crystal.py:1011, :1035). A loop tie moved in front of a lever would pass. Make the splices' tie its own part and leave out only that one from the lever tests.

## Then, in one pass

**V13-8 The marks: cut A's and B's on the collar, not the ring.** "Thread start clocked ±1 deg" (crystal.py:1293-1294) cannot be made on separately made parts. At P 1.5, 1 deg is 4.2 µm of axial travel. The 6g / 6H pitch-diameter tolerances alone spread the bearing flank by about ±12 deg, and the anodize shifts it further.
- Cut A's and B's mark on the collar's chamfer, as on today's top, so it no longer depends on where the ring's thread stops. Keep 0.4 x 0.2, dark, at 60 deg.
- Reword NOTES 2's parenthesis to "from below, the shade and the clamp ring hide them" if it still names the ring.
- For A with the lock (held): its Ø10.5 lock hole through the ring cannot be lined up by thread clocking either (it needs about ±0.3 deg). When that top comes back, drill the hole and its spot face in the assembled pair, or open it to Ø12. Note it under For later.

**V13-9 Today's left-hand ring.** The M96 x 1.5 LH thread does make the "on" turn and the cleaning check tighten the ring. It also makes the "off" turn's stop, and the counter-clockwise twist NOTES 2 forbids, loosen it. The row's "never loosen it" (crystal.py:530-531) is wrong. The silicone drags the ring with the shade (about 37F against the thread's about 8F; µ to confirm), and loosening slips feed on themselves.
- Add A's and B's 0.25 PTFE slip washer (hemi-slip-washer) under today's band. It passes at most about 5F, under the thread's 8F, so the shade cannot turn the ring either way.
- Keep the LH thread, engrave "LH" on both parts' hidden faces, and correct the row.

**V13-10 Threads on anodized parts.** The collar's "M96 x 1.5 6g" and the ring's "6H" (crystal.py:1288-1295) are both black anodized, with no allowance and no masking note. On a 60 deg thread the pitch diameter changes by 4 x the build-up per surface: 5 to 10 µm gives 40 to 80 µm, against 6g / 6H's 32 µm minimum allowance. The canopy's M4 already says TAPPED AFTER ANODIZING (:1310). This applies to every top.
- Write "6g / 6H after anodizing; cut 6e / 6G before a 10 to 15 µm coat", or "mask both threads".
- Put the fit on the first-article list.

**V13-11 American spelling, everywhere it prints.** pdftotext on the committed PDFs still finds "aluminium" 10 times in each main set (6 in v2), the bom.csv finish column "anodised" 9 times (6 in v2), and v2 "catalogue" twice, "LEVELLING" and "mains". V12.md:108-110 claims all of it.
- Apply the product's text_filter to the printed strings at drawings.py:1039 and :1007 and to the finish column bom.py writes, leaving the keys alone.
- Add ('catalogue', 'catalog'), ('LEVELLING', 'LEVELING') and ('Levelling', 'Leveling') to _US.
- Make build.py skip 'url', 'source' and any part-number field when filtering.
- Correct V12.md:108-110.

**V13-12 The render defaults.** lamp_site.py:233 now defaults CAP_BLACK to 'dielectric' (#2C2C2D, metallic 0, IOR 1.55, roughness 0.42), on the clamp, crown, gland, hub and the CANOPY=1 canopy (:385-386, :466-469). Re-running any live Hemisphere frame without new flags therefore changes its black hardware, before prototype item 6's sample check that RERENDER.md says comes first. The collar keeps its own black (:406-412; HEMI_COLLAR_CAP=1 makes it metallic in pass v2, RERENDER.md:26), and the carrier and stem stay SC.anodised() (#232326, metallic 0.85; lamp_site.py:226, :470-471). Pass v2 would draw three blacks for one finish, and today's mark on the metallic black that hid it.
- Default CAP_BLACK to 'metal' until item 6 signs off, and have pass v2 set CAP_BLACK=dielectric.
- Drive the collar (both branches), the carrier and the stem from the same switch, so all seven anodized parts share one black.
- List CAP_BLACK with pass v2's flags in RERENDER.md.
- CANOPY=1 loading the CAD canopy is intended, and the chair and cup restore the live picture: keep both.

**V13-13 The COB leftovers.**
- launch/first-articles.md orders ring boards (:21-22) but still tests "each of the three COBs ... at least 24.5 V at 85 °C" (:26), names "the COB's Tc point" (:27), "bought COBs" (:72) and "Order 3 COBs" (:99). Rewrite the driver headroom row for the ring boards:
  - both strings' voltage, cold and at temperature, against the 24-42 V window;
  - the two strings sharing current within ±5 %, at 108, 120 and 132 V (the driver row, components.json:887, asks for this and no test carries it);
  - the board's Ts point in the closed-shade test.
- The alternate driver is still COB-era: first-articles.md:22 keeps the EPtronics LD6W120-36-C0170-TL, and its row (components.json:893) still reads "22-36 V (a comfortable window for 24.5 V) ... about 560 lm". A ring board string runs about 33 V (12 x about 2.75 V, :878), so a 36 V ceiling leaves about 3 V, less for a high-Vf bin cold. Bench-test the alternate against the board's cold Vf, or drop it.
- PARTICULARS.md:24 is now right, but :21, :23, :25 and :27 still describe the COB build (575 lm, Vero 10, its cut-off, JA8 at 2700 K, 26 V DC). Mark them "COB build (v2's record)" or bring them to the ring boards. Tell me when it is done, and I will tell the site lane.

**V13-14 The tray and channel, buildability.**
- The U's corner relief has no size and is not drawn (the tu boxes at crystal.py:952-955 are square), and the callout's "four outer vertical corners" (:1328) is wrong: only the two at x -34 meet the folds. Call and draw "a 1.5 x 45 chamfer on the U's two vertical corners at x -34, the full height of the folds".
- The web's window starts at x -2.5 (crystal.py:1026), 0.3 from the left side flange's bend tangent (x -2.8), at the height where the shelf's left tab is fixed to that flange. Cut the window after forming, or add a bend relief.

**V13-15 Records and small texts.**
- V12.md:56-57: the flange's flat ends at about y -7.9 (the lip bend's outer radius), not -11.1, so each stud carries about 126 N, not 107. Nothing in the part changes.
- v2: its plunger row (bom.csv line 29) still speaks of "its ball clicking into a Ø3.1 dimple", which v2 does not cut (crystal.py:436). Freeze v2's other shared rows as *-v9 rows too.
- The printed total: 1712 + 1048 = 2760 g against "2.6 to 2.75 kg". Print "2.6 to 2.8 kg", and recompute the shade-off weight (about 1.66 to 1.74 kg).
- Cite ERP's lead gauge (18 AWG, 105 C, 300 V; ESS data sheet section 13) at the sleeve's row.

## For later: A with the lock (only if the owner leans to it)
Unchanged from the V12 list, plus V13-8's match-drilled lock hole.

## Order
1. V13-1 to V13-7, as one redraw of the splice corner and its texts.
2. V13-8 to V13-15, in one pass.
3. The V13 check. I will keep it lean: one critic and one skeptic on the splice corner, plus my own look at the texts.
