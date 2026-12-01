# fixed9 round 5 (1 Dec)

Made from bar_fix at f9baac30d, with LAMPS_ROOT at ecb1650c24, at 512 spp. This round sits beside the round-4 frame and does not replace it: the diff is not local (below).

- **F1, the 45 mm drink:** dropped. Clearing Mantle's plinth by 10 px took a 32 cm move left, to (7.80, 3.99), and there the glass stood 7 px under the red Core in the frame (`preview-p5-with-45mm-at-7.80.png`). Mantle's footprint also starts at x 7.805.
- **F2, the 30 mm drink:** moved to (8.59, 4.48), 3.5 cm left. The glass now spans x 955-1035 in the frame, so Tropos's corner at x 981-985 crosses it 26-30 px in from its left side. Its rim sits 6.1° from track-mantle's axis, at the 6° half cone; at 64 spp and 512 spp it shows no lit patch.
- **F3, the record:** track-mantle is aimed at (8.24, 4.40, 1.10) instead of (8.14, 4.30), at 4.0 instead of 5.0.
  - Record patches (`vinyl_patches.py`: left and right of the label, the front band; off the label, rim and arm): pooled median 50.7 → 31.3.
  - Plinth top 28.2 → 32.0. Label 0 px at 255. Red glow (560,760,760,800) mean RGB 46/27/26 → 46/26/25.

Masks: equipment 0 px, hidden 0 px. Reaudit: hidden 0, equipment 0.

Support: the 30 mm drink stands on counter-zinc, with a 0.3 mm gap and a 5 cm margin. Its ice rests 0.32 / 0.30 mm above the glass's real floor. Mantle reads 1.00 / 1.00, with a 1 mm gap and a 6 cm margin.

## The diff against ef5c74c51 (`fixed9.diff-vs-ef5c74c51.png`: yellow ΔL* > 3, red > 10)

It is not local. Three areas change beyond the glasses and the record:

1. **The throw's left half and the counter in front of it** (106-222, 767-850): median L* 6.0 → 27.0. The 45 mm glass at (8.12, 3.99) had been shadowing mantle-side, at 18 W/m², aimed along the counter's front at (8.5, 3.98). With the glass out, that beam reaches the throw. The throw's median goes 7.5 → 9.3 (target about 10); the corner holds at 16.5.
2. **The zinc to the right of Mantle** (700-1000, 820-900): median 17.8 → 27.4, p95 41 → 51. This is track-mantle's new aim: the beam lands on the counter there.
3. **Scattered small specks on Tropos and the shelves:** these are sampling noise at 512 spp.

Other levels hold: bottom band mean 11.4 → 11.4, counter before Mantle 19.5 → 21.8, pool 56.4 → 55.7, ceiling 9.2 → 9.0, frame mean 13.9 → 13.8.
