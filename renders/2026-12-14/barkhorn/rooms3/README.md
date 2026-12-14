# rooms3 roughs (14 Dec): the speakers' room and the Core's corner, rebuilt from real references

Low-sample roughs (48 spp, 960 × 640) for the coordinator's check and then the owner's. Nothing goes on the site. Each `*-board.jpg` shows the rough with the IDs and URLs of the references it mixes. No reference image is copied here.

Built by `spinoffs/barkhorn/campaign/rooms3/` (`rooms3.py` scenes, `rooms3_ext.py` builders, `make_textures.py` invented prints and weaves, `board.sh`). Assets are CC0 Poly Haven models and textures, or our own geometry. There are no brands, no real titles, no people and no pets.

| shot | what | lamps |
|---|---|---|
| W1 | speakers' room, the hero wall (S1 layout) | woven lamp 350 lm 2400 K (out of frame left), salt lamp 20 lm 2200 K, candle 12 lm, dusk at the window |
| W2 | speakers' room toward the leaded window (S2 evening) | the same |
| K1 | the Core's corner, chair, side table, bookcase (C4, C1, C3, C5) | the Core only (Fog, 200 lm, 2700 K) |
| K2 | the Core and its leaf and lace shadows (C2, C1) | the Core only |

Audits, all four frames:
- masks: equipment 0 px, hidden 0 px;
- HIDDENCAST: 0 hidden, 0 in frame;
- reaudit: hidden 0, equipment 0;
- CASTCHECK: 0.0 (no reflect-only cards in either room);
- real lights only: no light linking, no ray-visibility settings.
- Support: `render.py --support` covers products only (the Tropos pair and Mantle). Its four non-standing rows in W1 are parts of the Tropos cabinets themselves, not props. The props are placed at computed heights and checked by eye; one floating book stack was found and fixed.
