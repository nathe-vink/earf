M10b mouse presses in the fade, lost releases: the coordinator's press harness (press.js, mkbatch.py from
m10-prep2/press/tools on r46-owner-notes), launch re-created inline (headed on Xvfb :901, channel chromium, back/forward
cache on), xdotool for X11 input. Batches pb-cdp.json and pb-x11.json: M7C and M10b, Core and Hemisphere, chip and
LIGHT, held 40 and 120 ms, at +30..+200 ms after the first activation, interleaved. ana.py: lost = the press went down on
the new page and nothing followed (no pointerup, mouseup or click), with the pointerdown time after reveal in 20 ms buckets.
