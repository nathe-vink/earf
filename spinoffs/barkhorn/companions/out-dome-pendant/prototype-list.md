# Hemisphere: the prototype list (V12-14, 25 Nov 2026; V13, 30 Nov)

The first-article and prototype tests the drawings and NOTES send here. Copied into each Hemisphere package as
prototype-list.md by hemi_wiring.py. Each line: the test, how, what passes, and what it answers. None of these has been run.

| # | Test | How | Pass | Answers |
|---|---|---|---|---|
| 1 | UL 1598 17.21.1, the cord's strain relief | 156 N on the cord below the canopy for 1 min, the cord clamped in its two straps as NOTES 3 (5) says; once with a 6.0 cord and once with a 6.5 (both ends of the range). Then look at the channel's top flange for a permanent set (V12-2) | the cord moves 1.6 or less at the clamp; no set in the flange; the braid not cut (5.15.1.2) | the straps' squeeze and the channel's stiffness |
| 2 | UL 1598 17.39, the green screw's thread | the 10-32 green screw tightened to 1.6 N m in the plate's extruded hole (about 2 to 2.5 full threads against 6.14.2.11's two), out and in again | the thread holds, no strip | OPEN (6) |
| 3 | UL 1598 18.2, the bonding test | from the green screw to: the tray's outer wall and U (through their serrated joint screws), the clamp's channel and the gripper brackets (through their studs' M3 serrated flange nuts, Ø8), the canopy (through its cup-point set screws on the bare rim) | each path within 18.2's limit | the compressive-fastener bonds, which 6.14.3.1(f) ties to 18.2 |
| 4 | The half-fit | a shade let go mid-turn (pushed up, turned part way, let go): measure the force at the rim that turns it back to its entries; then wipe it with a cloth as a cleaner would | NOTES 2's "2 to 4 N" confirmed or corrected; the warning's wording checked against what happens | NOTES 2 (no gate: V11-12) |
| 5 | The hand mock-up of the splice corner | a printed or bent-up corner at full size, the real WAGO 221-412s, cord and leads, under a ceiling board at the plate's top: (a) a lever's nose caught with a nail or a small blade over the shelf's edge; (b) a conductor fed blind up into a down-facing entry through the shelf's open notch; (c) the splices drawn out and pushed back on their slack, with the lip ties as fitted (loose); the splices' tie cut and the spare fitted; (e) the entries' height (V13-1: y 7.4 expected), and where each conductor sits in its opening against the notch's back edge at y 5.6 (V14-3); (d) a PH1 screwdriver (shaft 75, slim handle) and a hand at the upper strap screw, from the front, tipped | each done in hand without taking anything else apart | what fixings_check cannot prove (a bare shaft and boxes): V12-10 |
| 6 | The anodized black and its mark | a sample of the crown's 6061, satin black anodized, with a 0.4 x 0.2 groove cut before anodizing (dark, no fill); photographed beside the render's dielectric black | the groove reads in the hand at arm's length and not from 2 m; the render's black matches the sample | V12-8, V12-13 (before pass v2) |
| 7 | The LED colors by tint | one ring board in each bin: Ember 2200 K; Poison and Fog 2700 K; Haze 3000 K; Dust, Acid, Ice and Smoke 4000 K, each in its shade | the same lumens in every bin; each tint's look signed by the owner | NOTES 6 |
| 8 | Clause 15, heat | the lamp in its canopy in a 25 C room, thermocouples on ERP's Tc point (the label face, 0.8 from the tray's inner wall), the hub, the collar | Tc under 70 C (estimated 34 to 41 C; at most 56 C in 40 C air) | OPEN (5) |
| 9 | The driver on edge | ERP's written OK for mounting the ESS010W on edge | a letter | OPEN (1) |
| 10 | Today's left-hand clamp ring (V13-9) | a witness line across ring and collar; 200 swaps and 200 cleaning checks | the line unmoved; if it moves, a slip washer under today's band (with its own size, gasket and torque) | V12-9 |
| 11 | The M96 x 1.5 fit after anodizing (V13-10) | the first collar and ring, cut 6e / 6G and anodized 10 to 15 µm, screwed together; gauge both | 6g / 6H after the coat; the ring runs down by hand to its shoulder | the thread allowance |
| 12 | The serialized pair's mark (V13-8) | each ring run down its own collar at the set torque, on the fixture keyed to the entry | the ring's mark at 60 deg ±3; pairs kept and checked by their engraved number (V14-1) | the one-way mark |

The lab's questions stay in NOTES 9, OPEN (1) to (7).

## Cord alone (2026-12-08, the owner: "Yes cord alone"; top A without the lock)

The lamp hangs from its cord alone under UL 1598 11.2.12 (a jacketed SVT-B cord, 2.3 kg at most; Hemisphere about 1.7 kg). Both strain reliefs are now its supports. These tests come from the lamps lane's scope of 2026-12-08. The packages with cables (top A with the lock, top B) are unchanged and do not need them.

| # | Test | How | Pass | Answers |
|---|---|---|---|---|
| 13 | UL 1598 17.21.1, the lamp end's grip | 156 N on the cord above the cap for 1 min, the cord in the Lapp 53112005 (hemi-cord-grip-sole) torqued as its sheet says; once with a 6.0 cord and once with a 6.5 | the cord moves 1.6 or less at the grip; the braid does not slide over the SVT-B jacket; the braid not cut (5.15.1.2) | whether a sealing gland holds the lamp [UNCONFIRMED: its retention and cage material not read on Lapp's sheet] |
| 14 | UL 1598 5.7.1.6(c), the grip's polymer at 4 x | if a plastic part of the grip carries the lamp (the SKINTOP's clamping cage, polyamide as far as known here): about 66 N (4 x 1.69 kg) on the cord at the grip, held at the grip's temperature measured in test 8 | no break, no slip past 1.6 | the plastic in the load path |
| 15 | The hang | each of the eight shades fitted in turn, the lamp hung on its cord alone at the standard drop | the rim level to 1 deg (its two sides within 3.5 mm below the ceiling); nothing on site adjusts it | the balance: 1 deg is about 1.2 mm of the centre of mass off the axis (estimate: the pivot at the cap's top, rim + 126; the centre of mass about rim + 55, not computed). If it fails: a factory balance trim, not a site step |
| 16 | Twist | 200 shade swaps (with test 10's), the hand on the shade only, the lamp on its cord | the grip not turned or loosened; the cord's conductors whole at both ends (continuity, no broken strands at the grip's or the straps' exit) | the cord now takes the swap's torque |

FALLBACK (PROPOSAL, not drawn), if 13 or 14 fails: a metal cord clamp inside the hub, two screwed steel straps on a bracket like the canopy's (each stopping so the cord is squeezed 1.0 to 1.5 in depth), the lamp's load into the hub's metal; the gland kept as a bushing and seal only. It redraws the hub's top; the outside does not change.
