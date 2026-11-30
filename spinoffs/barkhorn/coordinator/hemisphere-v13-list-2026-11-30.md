# V13 for the Hemisphere top (the pick: A without the lock), 30 Nov 2026

From the V12 check of r32 baa93f1e17 (wf_d7796a50-905: a splice-corner-and-code critic and a mechanics-texts-and-build critic, each with a skeptic; full result `coordinator/hemisphere-top-v12-critics-2026-11-30.json`). The first V12 check was lost to the usage limit and a container restart; this lean re-run verified that run's four unverified splice findings. Where a skeptic overruled or extended its critic, this list takes the skeptic's view. The draft of this list was checked for accuracy and completeness against that result and the CAD (wf_c70a26f0-d19), and its corrections are in. Line numbers are at baa93f1e17.

## Verdict
A without the lock is READY AFTER ONE MORE PASS. Nothing visible changes: V13-8 keeps the ring's mark by making the ring and collar a serialized pair. No owner question.

- Nothing in V12 makes the lamp unsafe to hang or touch. The worst item, V13-1, is a listing nonconformity on the driver's Class 2 output (24-42 V DC), not a fire or shock risk. It still must be fixed, and the check that should have caught it tests the wrong place.
- Where the pass lands:
  - V13-1 to V13-7: the splice corner and its texts;
  - V13-8 to V13-10: the clamp parts (the collar, the ring, today's stack);
  - V13-12: the render code;
  - V13-13: the launch texts;
  - V13-11 and V13-15: the package texts.
- What holds:
  - All five packages rebuild at baa93f1e17 with "checks: ok; 0 clash(es)". The BOMs and CSVs are byte-identical to the commit, and the PDF text differs only in the issue date.
  - The weights: 1611 / 1712 / 1693 / 1590 g, the canopy 1048 g.
  - top_check (wrong turns 9 mm3, the control 111 mm3; the lock 0.00 / 14.2 / 40.5).
  - The text_filter changes nothing for products that do not set it.
  - The straps' seat, the cord step and the cut lengths (V12-5, V12-7). A 6.0 cord loses nothing and a 6.5 cord 14.7 %. Cutting about 70 above the mark leaves 53 of conductor, against seated routes of about 40 and 48.
  - The sleeve at the LED-lead exit meets 5.14.1(c), and its 4.4 bore takes ERP's 18 AWG leads (ESS data sheet section 13).
  - fixings_check passes at baa93f1e17 (I ran it, 53 s), but only because its entry tests sit at y 8.9 (V13-1). The critic's fixed copy (V13-1's entries and notches, on a 1.0 shelf) passes lock on and off, 36 of 36 room tests clear.
- The other packages: today's top, A with the lock and B carry the same canopy, so V13-1 to V13-7 apply to all four. Today's top also takes V13-9. A with the lock's held items stay held (For later).

## First: the splice corner, one redraw

**V13-1 The splice entries where they really are, and a shelf that keeps the conductors off its edges.**
- The CAD draws each 221-412's entries at the housing's mid-height, y 8.9 (EY_ = 8.9, crystal.py:994), at x 2.25 / 8.75 / 15.85 / 22.35. AutomationDirect's K007 end view of the 221-412 (a SOLIDWORKS export), scaled on its own 8.2 dimension, puts the throat 0.75 to 4.67 above the base and the openings ±2.82 from the housing's center. WAGO's data sheet photo shows them low, under the lever noses. With the base on the web at y 4.6, the real entries are at about y 7.3 to 7.4 and x 2.7 / 8.3 / 16.3 / 21.9. (WAGO's 3D model was not reached; the two sources agree.)
- The notches' back edge is at y 7.4 (crystal.py:1048; callout :1348), so each conductor bears on a cut edge of 1.0 sheet. UL 1598 5.14.1 does not allow that under 1.1 sheet without a 120 deg roll, a 1.2 bushing or glass sleeving. At EY 7.4, all 12 of fixings_check's entry tests hit the shelf on every top (2.262 mm3 for the Ø2.4 rod).
- fixings_check (EY 8.9 at :70) and the section (section_v12.py:74-79, cut at y 8.9) test where the real part has no entry.
- The fix:
  - (a) Draw the entries at y 7.4 and x 2.7, 8.3, 16.3, 21.9 (crystal.py:994), and move the conductors' runs with them.
  - (b) Make the shelf 1.6 sheet, which takes it out of 5.14.1's under-1.1 list. Cut the notches back to y 5.6, 4.0 wide, centered on the real entries, with their edges broken 0.3 like the window's (crystal.py:1342). A 1.0 shelf notched back that far leaves a 1.0 spine that reaches about 170 MPa at 6 to 17 N pushed down on the splices; at 1.6 it is back to V12's strength (15 to 44 N). A non-metallic shelf would also do.
  - (c) Grow the 1.6 shelf UPWARD and keep the cord's run at z 25.4. Its underside stays at 26.6, its top goes to 28.2, and the splices and LZ rise 0.6, leaving a pocket of 20.2 over WAGO's 18.8. Recheck the lever and nose boxes, the tie's height and the pocket's stack against the sheet parts' tolerances. Do NOT lower the run instead:
    - Cord conductor B runs diagonally from x 1.4 to its entry and crosses over A's black LED lead in the web's window (about x 8.3, y 4.3 with the new x). Today they clear by 0.2 (the cord at z 25.4 over the lead at z 23.2, both drawn Ø2.0). At z 24.8 they overlap by 0.4.
    - The lead cannot go lower: its underside is already 0.2 above the window's lower edge at z 22, which V12-3 holds 5.0 from the upper strap's PEM nut (PEM asks 4.8).
    - Under a shelf grown downward, cord B would need z 25.4 or higher to clear the lead and z 24.8 or lower to clear the shelf's underside. No height does both.
    - If growing upward does not work, route cord B over the black lead behind the web, where there is height, before it drops through the window.
  - (d) fixings_check: EY 7.4 with the new x (:70, :80), and a second pass at 7.9.
  - (e) Re-cut the section at y 7.4.
- The hand mock-up (prototype list item 5(b)) confirms the entry height.

**V13-2 The shelf's joint.** "Spot-welded, two welds a side" (crystal.py:1344; part note :1203-1205) cannot be made. Each tab's flat is about 4.0 x 5.0 after its R 1.0 bend, while RWMA's low-carbon-steel schedule for a 0.040 in piece asks an electrode face up to 6.35, a contacting overlap of 1/2 in, and spacing between welds. The inside electrode would also have to press along x inside the 33.4 gap: awkward, not impossible.
- Call TIG tacks on each tab's front edge (y 10.6) and bottom edge (z 20.6), which are open to the channel's front and bottom. Or call a laser stake weld through each flange from outside. The back vertical edge (y 6.6) sits 2.0 in front of the web, under the shelf's flat, and is reachable only through the 2 x 2 corner cut. Tack before plating.
- With V13-1's 1.6 shelf, the inside bend is R 1.6, so the tab's flat against the flange shrinks: size the tab for the tacks.
- Rivets do not fit. The side flanges stop at y 13.8 and the tab starts at y 6.6 behind the shelf's corner cut, so a tab can be at most about 7 along y, short of a Ø2.4 rivet's edge distance. On the -x side the flange's outer face is 1.0 from the tray's inner wall, so a rivet's head or set tail has 1.0 at most there. Twisted tabs through slots fail on that side for the same reason, and WAGO's 221-500 carrier (17.5 x 25.5 x 77.6) is far bigger than the pocket.
- Tolerance the tabs' outer faces 33.4 -0.2 / -0.6 so the shelf drops between the flanges, and clamp each tab to its flange for the tack. A 1.0 tab flexes enough not to need this; a 1.6 one is about four times stiffer.
- Correct the callout, the part note and V12.md (a).

**V13-3 The LED-lead hole.** The Ø6 hole at (y -54.25, z 32.05) (crystal.py:1000) fills the tray U's 6.0 end gap. It leaves a 0.75 web to the inner wall's end edge in 1.0 sheet, and the cutting cylinder (x -9 to -6) also notches the end wall's end 0.25 deep, which the callout (:1329-1330) does not call. It can be laser cut, but the web is thinner than the sheet.
- Make it Ø5.5 at y -54.0, cut through the inner wall only (x -8 to -7). Its edges are then at -56.75 and -51.25: a 1.25 web, 0.25 inside the end wall's face, and the Ø5.0 sleeve passes with 0.25 a side.
- Or move the driver 1.5 toward +y and keep Ø6 at y -53.5, rechecking the input leads in the +y gap (7 becomes 5.5).
- Update the U's callout and the lead path's y.

**V13-4 The ties.**
- The drawn tie round both splices (crystal.py:1032-1034) is 78.0 at its mid-line. The row's class, Panduit PLT.6SM-C (components.json:1099), is 71 long and 1.8 wide and closes on bundles up to Ø15, about 47 round. The row's "2.5 wide" contradicts it.
- The site re-tie is awkward: through one 1.3 x 3.0 slot, behind the web, and out through the other 28 away. It is not blind, because the pocket behind the web is open from below between the lip's lower edge (z 34) and the web, so the path at z 35 to 38 can be seen and guided with pliers.
- NOTES 3 (5) and the diagram ask for "a new tie", but every tie is fitted at the factory. UL 1598 5.2.3 wants the parts needed to complete a luminaire shipped together, or shipped separately and marked.
- Split the row:
  - The splices' tie: PLT1.5M-C class (142 long, 2.5 x 1.1, bundles to 32).
  - The two loop ties: PLT.6SM-C class (71, 1.8 x 0.8).
- Draw the splices' tie with its head in front of the levers, where it can be seen and cut. The splice row says "nothing in front of them to 19 from their backs", so change that text: the head sits inside the lever sweep only because the tie is cut before a lever opens. V13-7 leaves that tie out of the lever test; keep it in the nose and the other room tests.
- For the site: ship one spare splices' tie in the installation bag and say so in NOTES 3 (5), the diagram and the row. Or use a releasable tie of the same size, released and re-cinched on site with no threading (part number to confirm).
- Check the tie's thickness against the 1.3 slots after forming. If the slots go to 1.5, widen them toward +x: their -x edge is already 0.5 from the flange's bend tangent.
- Update weights.py's tie count if a spare ships.

**V13-5 The LED leads' slack.**
- Each slack loop is tied round both legs and through the lip at z 36.5 to 39 (crystal.py:1001-1012). The tie grips the down-leg that runs on to the entry, with the loop's top above it. Below the tie each lead has 38.8 to its entry, which is exactly its seated route.
- So with the ties cinched, a splice draws out only about 12 to 15, on a taut lead pulled over the lip's lower edge, which has only the general 0.2 break (crystal.py:1264). The loop's 24 to 28 of detour sits above the tie and can be used only if the tie is cut or loose.
- NOTES 3 (5) (crystal.py:1823-1824, "the conductors' fold gives about 20") and the splice row (components.json:1054) credit about 20. The diagram gives no figure.
- As drawn, the lip ties are loose (0.2 and 0.7 clear of the legs), but no text says so.
- The fix:
  - Tie round the driver-side leg only, so the slack lies between the tie and the entry. Or say plainly that the lip ties are loose retainers the leads slide through. Or add "cut the two lip ties too", and ship spares with the longer tie.
  - Break the lip's lower edge 0.3, like the window.
  - Make the texts say what the hand gets: about 15 as tied, or about 20 once the slack can feed.
  - Run prototype item 5(c) with the ties as fitted.

**V13-6 Which lever to open (a nit).** The four entries in a row are cord, black, cord, red (x 2.25, 8.75, 15.85, 22.35; crystal.py:994, :1003, :1068). The texts say "open each splice's inner lever" and "the outer entries". These are right if "inner" means nearer the canopy's axis, as the code comment at crystal.py:989-992 uses it, but nothing printed says so. The places: NOTES 3 (5) (crystal.py:1824), NOTES 8 (:1856), hemi_wiring.py:40 and :58, the driver row (components.json:887), the splice row (:1054) and the section caption (section_v12.py:79). The splices are wired drawn out and in hand, where the entry already holding a wire is plain to see, so this is cheap wording, not a risk.
- Replace "inner / outer" with "open the splice's empty lever; the LED lead's lever stays shut".
- A four-lever sketch on the diagram is optional.

**V13-7 fixings_check sees every tie and every crossing.**
- Its lever-box tests leave out the whole 'ties' part (fixings_check.py:81), which joins the two loop ties, which are never cut, with the splices' tie (crystal.py:1011, :1035). A loop tie moved in front of a lever would pass. Make the splices' tie its own part and leave out only that one from the lever tests.
- Add a clearance test between the cord's conductors and the LED leads. Its entry tests leave out 'cord' and 'driver' (fixings_check.py:84), and fabkit's clash check reports only overlaps above 1.0 mm3 (studio/fabkit/checks.py:52), so the 0.5 mm3 crossing in V13-1 (c) would pass both.

## Then, in one pass

**V13-8 The marks: serialize each clamp ring with its collar.** "Thread start clocked ±1 deg" (crystal.py:1293-1294) cannot be made on separately made parts. At P 1.5, 1 deg is 4.2 µm of axial travel; the 6g / 6H pitch-diameter tolerances alone spread the bearing flank by about ±12 deg, and the anodize shifts it further.
- Make each ring and collar a serialized pair. Run the bare ring down to its shoulder at the set torque, cut its mark offset by the shift measured on the first article after anodizing, and keep the pair together through anodizing. Call ±3 deg (about ±2.7 sideways), checked on a fixture keyed to the entry.
- This keeps the ring's 5-long groove and the look, and NOTES 2's "the mark on its clamp ring" (mark_, crystal.py:1765) stays right. Strike only the ±1 deg clocking from the clamp callout (:1293-1298) and write the pair and ±3 deg in its place.
- Do not move A's and B's mark to the collar. A's and B's collar stands only 0.5 above its ring (crystal.py:214, :403), and its 0.9 x 45 chamfer runs 0.4 below the ring's top. A mark there would be a notch about 0.4 wide and at most 0.5 tall, about 4.7 in from the ring's Ø104 face, replacing the ring's 5-long groove. That is a visible change on the pick. Today's collar stands 3.0 above its ring, so today's chamfer mark is fully exposed and stays as it is.
- For A with the lock (held): its Ø10.5 lock hole through the ring cannot be lined up by thread clocking either (it needs about ±0.3 deg). When that top comes back, drill the hole and its spot face in the assembled pair, or open it to Ø12. Noted under For later.

**V13-9 Today's left-hand ring.** The M96 x 1.5 LH thread does make the "on" turn and the cleaning check tighten the ring. The row "never loosen it" (crystal.py:530-531) is true for those two actions but implies the ring is now safe. The "off" turn's stop, and the counter-clockwise twist NOTES 2 forbids, loosen it. The silicone drags the ring with the shade (about 37F against the thread's about 8F; µ to confirm), and loosening slips feed on themselves.
- Now: correct the row to say which actions loosen it. Engrave "LH" on both parts' hidden faces. Put a witness line across ring and collar on the prototype list, checked unmoved after 200 swaps and 200 cleaning checks.
- If the witness line moves, add a slip washer under today's band, with three things that go with it:
  - (1) thin today's outer silicone ring to 0.75 (it is 1.0 under the band, crystal.py:378), or the washer overlaps the band by 0.25; the clash check would not report it, because slip-washer pairs are allowed to touch (:1935);
  - (2) today's washer needs its own size (about Ø96.4 inside, since today's gasket and band start at r 48.2 against A's and B's r 50.2) and its own gasket row;
  - (3) today's ring is set by torque (:1295, :536-537), and with PTFE under the band the same torque would squeeze the acrylic and silicone about three times as hard (F about T/13 against about T/45), so re-set the torque or measure the squeeze.

**V13-10 Threads on anodized parts.** The collar's "M96 x 1.5 6g" and the ring's "6H" (crystal.py:1288-1295) are both black anodized, with no allowance and no masking note. On a 60 deg thread the pitch diameter changes by 4 x the build-up per surface: 5 to 10 µm gives 40 to 80 µm, against 6g / 6H's 32 µm minimum allowance. The canopy's M4 already says TAPPED AFTER ANODIZING (:1310). This applies to every top.
- Write "6g / 6H after anodizing; cut 6e / 6G before a 10 to 15 µm coat", or "mask both threads".
- Put the fit on the first-article list.

**V13-11 American spelling, everywhere it prints.** pdftotext on the committed PDFs still finds "aluminium" 10 times in each main set (6 in v2), and the bom.csv finish column prints "anodised" 9 times (6 in v2). v2 also prints "catalogue" twice, "LEVELLING" and "mains". V12.md:108-110 claims all of it.
- Apply the product's text_filter to the printed strings at drawings.py:1039 and :1007 and to the finish column bom.py writes, leaving the keys alone.
- Add ('catalogue', 'catalog'), ('LEVELLING', 'LEVELING') and ('Levelling', 'Leveling') to _US.
- Leave v2's "mains" as it is. v2 is the superseded record.
- Hardening, not a fix: make build.py skip 'url', 'source' and part-number fields when filtering. Nothing in the Hemisphere packages is touched today.
- Correct V12.md:108-110.

**V13-12 One black for every anodized part.** lamp_site.py:233 defaults CAP_BLACK to 'dielectric' (#2C2C2D, metallic 0, IOR 1.55, roughness 0.42), on the clamp, crown, gland, hub and the CANOPY=1 canopy (:385-386, :466-469). Keep that default: V12-13 decided it, and the old metallic black is the known-wrong one. But the collar keeps its own black (:406-412; HEMI_COLLAR_CAP=1 makes it metallic in pass v2, RERENDER.md:26), and the carrier and stem stay SC.anodised() (#232326, metallic 0.85; lamp_site.py:226, :470-471). So pass v2 would draw three blacks for one finish, and today's mark on the metallic black that hid it.
- Put the collar (both branches), the carrier and the stem under the same switch, so all seven anodized parts share one black.
- List CAP_BLACK with pass v2's flags in RERENDER.md.
- Any frame re-rendered from this commit on draws the new black. The bar frames now in progress read the lamps at ecb1650c, which is older; I am telling the speaker lane to keep that pin until the black is signed off on a sample (prototype item 6).
- CANOPY=1 loading the CAD canopy is intended, and the chair and cup restore the live picture: keep both.

**V13-13 The COB leftovers.**
- launch/first-articles.md orders ring boards (:21-22) but still tests "each of the three COBs ... at least 24.5 V at 85 °C" (:26) and names "the COB's Tc point" (:27). Rewrite the driver headroom row for the ring boards:
  - both strings' voltage, cold and at temperature, against the 24-42 V window;
  - the two strings sharing current within ±5 %, at 108, 120 and 132 V (the driver row, components.json:887, asks for this and no test carries it);
  - the board's Ts point in the closed-shade test.
- Change first-articles.md:72 ("bought COBs") and :99 ("Order 3 COBs") to ring boards.
- The alternate driver is still COB-era: first-articles.md:22 keeps the EPtronics LD6W120-36-C0170-TL, and its row (components.json:893) still reads "22-36 V (a comfortable window for 24.5 V) ... about 560 lm". A ring board string runs about 33 V (12 x about 2.75 V, :878), so a 36 V ceiling leaves about 3 V, less for a high-Vf bin cold. Bench-test the alternate against the board's cold Vf, or drop it.
- PARTICULARS.md:24 is now right, but :21, :23, :25 and :27 still describe the COB build (575 lm, Vero 10, its cut-off, JA8 at 2700 K, 26 V DC), and :28 says "a quarter-turn bayonet" where the bayonet is 30 deg, lift-turn-lower (crystal.py:514). Mark the COB rows "COB build (v2's record)" or bring them to the ring boards, and correct :28. Tell me when it is done, and I will tell the site lane.

**V13-14 The tray and channel, buildability.**
- The U's corner relief has no size and is not drawn (the tu boxes at crystal.py:952-955 are square), and the callout's "four outer vertical corners" (:1328) is wrong: only the two at x -34 meet the folds. Call and draw "a 1.5 x 45 chamfer on the U's two vertical corners at x -34, the full height of the folds".
- The web's window (crystal.py:1024; comment :1022-1023) starts at x -2.5, 0.3 from the left side flange's bend tangent (x -2.8), at the height where the shelf's left tab is fixed to that flange. Cut the window after forming, or add a bend relief.

**V13-15 Records and small texts.**
- V12.md:56-57: the flange's flat ends at about y -7.9 (the lip bend's outer radius), not -11.1, so each stud carries about 126 N, not 107. Nothing in the part changes.
- v2: its plunger row (bom.csv line 29) still speaks of "its ball clicking into a Ø3.1 dimple", which v2 does not cut (crystal.py:436). Freeze v2's other shared rows as *-v9 rows too.
- The printed total: 1712 + 1048 = 2760 g against "2.6 to 2.75 kg". Print "2.6 to 2.8 kg", and recompute the shade-off weight (about 1.66 to 1.74 kg).
- Cite ERP's lead gauge (18 AWG, 105 C, 300 V; ESS data sheet section 13) at the sleeve's row.
- Still to confirm, from V12: whether McMaster 90374A211 is zinc-plated or plain (it is in the bond path), and Grand Brass's black cord SKU.

## For later: A with the lock (only if the owner leans to it)
Unchanged from the V12 list, plus V13-8's match-drilled lock hole.

## Order
1. V13-1 to V13-7, as one redraw of the splice corner and its texts.
2. V13-8 to V13-15, in one pass.
3. The V13 check, kept lean: one critic and one skeptic on the splice corner, the clamp parts (V13-8 to V13-10) and the lead-to-lead clearance, plus my own look at the texts.
