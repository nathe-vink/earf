# V14 for the Hemisphere top (the pick: A without the lock), 1 Dec 2026

From the lean V13 check of r32 c5bd8c63c9 (wf_6dd46fa4-2a8: one critic and one skeptic; full result `coordinator/hemisphere-top-v13-critics-2026-11-30.json`), plus my own check of the texts. Where the skeptic overruled or extended the critic, this list takes the skeptic's view. Line numbers are at c5bd8c63c9.

## Verdict
V13 did what the V13 list asked. Nothing in it makes the lamp unsafe or changes another product.
- All five packages rebuild with "checks: ok; 0 clash(es)", and their BOMs, cut lists, checks and drawing text are byte-identical to the commit.
- fixings_check passes lock on and off (48 of 48 room tests; cord B 0.200 from the black LED lead, measured independently), and top_check is unchanged.
- The entries match K007 (x 2.68 / 8.32 / 16.28 / 21.92 against the drawn 2.7 / 8.3 / 16.3 / 21.9).
- The 1.6 shelf leaves 1.4 under the plate (1.9 at K007's 18.3 length).
- The TIG tacks can be reached.
- No British spelling is left in what the packages print.
- Products that do not set text_filter are unchanged (the Moon pendant built with V12's and V13's fabkit to the same output).

A WITHOUT THE LOCK IS READY AFTER THESE SMALL FIXES: callouts, two texts, one hole size and the test file. There is no redraw of the splice corner, nothing visible changes, and there is no owner question. I will check V14 myself from its diff; no new review round.

## The fixes

**V14-1 Number each serialized pair.** The collar and ring callouts (crystal.py:1300-1301, :1307-1310) say SERIALIZED and "the pair anodized together", but give no pair number and no place for it. Both threads are called AFTER ANODIZING, so the two parts are coated apart. A ring on the wrong collar lands its mark far outside ±3 deg (the pitch-diameter spread alone is about ±12 deg), which means scrap or trial-matching.
- Add to both callouts: "the pair's number engraved on a hidden face of each (the ring's inner face; the collar's bore or underside), before anodizing", in the same way today's top engraves LH.
- Add "pairs kept and checked by number" to prototype item 12.

**V14-2 The lead sleeve and its hole.** The hole is now Ø5.5 at y -54.0 (crystal.py:1009-1010), and the sleeve is drawn Ø5.0 outside and Ø4.4 inside. But the row (components.json:1108, hemi-lead-sleeve: "about 4.5 inside, wall 0.3 or more") sets no outside limit, and real acrylic-coated glass sleeving of that bore comes about Ø5.3 to 5.4 outside. Talmir's NEMA VS-1 Type 6 Grade C1, for example, is a 4 ±0.5 bore with a 0.45 nominal wall. That leaves 0.05 to 0.1 a side in a Ø5.5 hole, and a 0.5 wall will not pass at all. A sleeve that will not fit tempts the assembler to leave out the 5.14.1(c) protection.
- Name a real sleeve class in the row: NEMA VS-1 Type 6 Grade C1 or equal, bore 4.0 or more (two Ø2.0 leads), wall about 0.45, outside Ø5.4 max.
- Open the hole to Ø5.8 at y -54.0, through the inner wall only. Its edges fall at -56.9 and -51.1, which leaves 1.1 to the inner wall's end edge (y -58), and a Ø5.4 sleeve stays 0.3 from the driver's -y end (y -51) and from the end wall's face (y -57). Check those numbers in the CAD, and draw the sleeve at Ø5.4 outside.
- Do not move the hole to y -53.75 with Ø6.0: that puts the sleeve 0.0 to 0.25 from the driver's end.

**V14-3 fixings_check: take the splice numbers from crystal.py, and test toward the web.** This is a note-level gap, but cheap to close.
- fixings_check types in LZ 28.2, the entry x and EY 7.4 / 7.9 (fixings_check.py:72, :82, :86) instead of reading crystal.py:1002-1003. A copy with every conductor drawn 0.05 from its notch's back edge still passed.
- The 7.9 rod (y 6.7 to 9.1) can never reach the back edge at y 5.6.
- What guards V13-1 today is the 1.6 shelf and the zero-tolerance pair test, not these rods.
- The fix:
  - Export the splice corner's numbers from crystal.py (for example SPLICE = dict(LZ=..., EY=..., ENT={...})) and build the rods and the lever and nose boxes from them.
  - Add a distance test from each cord conductor and each LED lead to splice-shelf and the channel, passing at 0.05 or more. Today's minimums are 0.20 to the shelf and 0.10 to the lip.
  - Run the second entry pass at y 6.9 (toward the web) as well as 7.9.
  - Add to prototype item 5(e): record where a conductor sits in its opening relative to the notch's back edge at y 5.6.

**V14-4 A with the lock (held): print a buildable lock hole.** The hemi-lock row (components.json:998; it prints once in top A's sheets and twice in its BOM) still says "the clamp ring's thread start is clocked to the collar's, so screwed down to its shoulder it lands at one angle, and both holes are machined before anodizing". crystal.py:1313 also keeps the Ø10.5 lock hole "machined before anodizing", next to the new ±3 deg pair text (:1307-1310). The V13 list says that hole needs about ±0.3 deg, so as printed, that package cannot be built if the owner chooses the lock. Replace both with: "the Ø10.5 lock hole and its spot face drilled through the assembled, serialized pair (or opened to Ø12)". The pick's package is clean: it prints no clocking.

**V14-5 Today's ring thread callout.** crystal.py:1306 and :1311 print "THREAD: M96 x 1.5, 6H AFTER ANODIZING (cut 6G before a 10 to 15 µm coat; V13-10) LH (V12-9 ...", which puts LH where a machinist can miss it. Keep the class and LH together and move the parenthetical after them: "THREAD: M96 x 1.5-6H-LH, AFTER ANODIZING (cut 6G before a 10 to 15 µm coat)".

**V14-6 The channel's slot note.** crystal.py:1358 says that if the tie slots go to 1.5, "widen them toward +x; 0.5 or more clear of the bends". That is wrong for the +x slot (x 25.6 to 26.9): its +x edge is already 0.5 from the +x flange's bend tangent (29.0 - R 1.6 = 27.4). Write "widen each away from its own bend".

**V14-7 PARTICULARS.md, two stale lines (pre-V13).**
- Line 20 says "Canopy with its driver about 0.3 kg" against the computed 1049 g. Write "about 1.05 kg".
- Line 29 says "Canopy: black cast acrylic, polished, over a steel crossbar and enclosure" against the CAD's satin black anodized aluminum canopy (crystal.py:1182). The live site already says the right thing ("a canopy of satin black anodized aluminum, 150 mm across"; "the canopy about 2.3 lb (1.0 kg)"); make the sheet match it.

**V14-8 The spelling filter, hardened.** The part numbers sit in the library's 'model' and 'alternate' fields, which the filter still respells. Nothing changes today, but build.py:64's keep list protects 'url', not those fields. Make crystal._us replace whole words only, and leave alone any token that holds a digit, so a model code can never change.

**V14-9 Two notes, no part change.**
- The cord's two conductors now touch in the CAD (0.00 at x 0.27, y 2.23, z 25.4, where cord B's diagonal leaves its drop at the window). They are the same Class 2 cord, both insulated, and no check can see it because both are inside the 'cord' part. Say so in fixings_check's V13-7 comment, or lap cord B's corner less so the drawing shows them side by side.
- Update V13.md for V14-2 (the sleeve) when you record V14.

## Order
All of V14-1 to V14-9 in one pass, then a rebuild of the five packages, fixings_check and top_check lock on and off. Send me the commit and the diff of the printed texts. I check it myself.
