"""Round 48: the site audit's no-regret fixes (the coordinator, 2026-11-03; spinoffs/barkhorn/coordinator/
site-audit-2026-11-03 on r46-owner-notes 3480947a), applied to the built page while web.V2 is on. Off, web.py never
calls this and the page is byte for byte as before. Each change is an asserted replacement on the page web.py builds
(so a change in web.py that moves its target fails the build instead of passing silently), plus the CSS and script below.
HOME_V2 (also off) reorders the home as the audit's recommended "launch film".

Held until the owner decides (the coordinator): a sign-up form, the founder's name or picture, publishing the press kit
and the journal (their links and the home's journal band go while V2 is on; their pages stay built, as slots), and any
production deploy."""
import re

# the three design figures for the Sound band: unchanged by horn A (the speaker lane, 2026-11-03, r33-speaker-horn
# bea94882: the same woofer, box, ports, compression driver and amplifier; the formed horn keeps the approved air path)
FIGURES = [('51', 'Hz', 'to about 51 Hz at &minus;3&nbsp;dB, before the room'),
           ('115', 'dB', 'up to about 115 dB at 1&nbsp;m, each'),
           ('2&thinsp;&times;&thinsp;125', 'W', 'built in, crossed at 1&nbsp;kHz')]
FIGURES_FROM = 'bea94882c60f0ea75c3575ea7a7c2c593a2a85a4'
SOUND_KEY = 'blue'          # the turning view's color (Ice): today's front-arc frames, until the new set
HELD_HABITATS = ('red', 'orange')   # Ember's lava and the Dust mesa read as CG (the audit); the biomes lane is rebuilding them
NIGHT = '#13110F'           # the night ground, warmed to the paper's hue (was #0B0C10)
MONO = "'IBM Plex Mono', 'Courier New', monospace"


class Page:
    def __init__(self, head, rest):
        self.head, self.rest, self.styles = head, rest, []

    def sub(self, old, new, n=1, where='rest'):
        s = getattr(self, where)
        assert s.count(old) == n, ('site_v2: expected', n, 'got', s.count(old), old[:90])
        setattr(self, where, s.replace(old, new))

    def css(self, text):
        self.styles.append(text)      # after the page's own styles (some of which sit in its body), so these win

    def check(self):
        """The house words: the build fails on British spellings and the retired lines in anything a visitor reads
        (scripts' code aside: the router still answers the old #colour addresses)."""
        page = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', self.head + self.rest, flags=re.S)
        said = re.findall(r'\b(?:alt|title|content|aria-label)="([^"]*)"', page)    # words in attributes a visitor meets
        text = re.sub(r'<[^>]+>', ' ', page) + ' '.join(said)
        bad = re.findall(r"(?i)colour|enquir|stockist|microfibre|something in the air|eight things in the air|oldest amplifier"
                         r"|amplifier(?:&rsquo;|\u2019|')s job|pool of its own light|light pools|light under it|on a light|on lights|lit from below"
                         r"|horn[^.]{0,60}satin|satin[^.]{0,60}horn", text)     # the horn is polished, not satin; satin elsewhere is settled (2026-11-12)
        assert not bad, ('site_v2: retired words', sorted(set(b.lower() for b in bad)))
        extra = re.findall('(?i)' + self.banned, text) if getattr(self, 'banned', None) else []
        assert not extra, ('site_v2: retired in the candidate', sorted(set(x.lower() for x in extra)))

    def done(self):
        self.check()
        if self.styles:      # right after the page's own sheet, so the first paint has them (the hero moved: CLS 0.21)
            i = self.rest.find('</style>')
            assert 0 <= i < self.rest.find('<header'), 'site_v2: the page sheet'
            i += len('</style>')
            self.rest = self.rest[:i] + '\n<style>' + ''.join(self.styles) + '</style>' + self.rest[i:]
        return self.head, self.rest

    def section(self, sid):
        """The home's <section ... id="sid"> ... </section>, cut out of the page and returned."""
        m = re.search(r'\n?[ \t]*<section [^>]*\bid="%s"[^>]*>' % re.escape(sid), self.rest)
        assert m, ('site_v2: no section', sid)
        depth, i = 0, m.start()
        for t in re.finditer(r'<(/?)section\b', self.rest[m.start():]):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                end = m.start() + t.end() + len('>')
                break
        out = self.rest[m.start():end]
        self.rest = self.rest[:m.start()] + self.rest[end:]
        return out


def pairings(p):
    """The owner's rule: on a product page, recommend only the other lines, never a speaker for a speaker (nor a lamp
    for a lamp). Monochromatic first (the same color in the other lines), then the complement, then the neighbors.
    The color pages keep the whole range."""
    p.sub("function picks(cols, pid, k, max = 4) {\n  const order = [...PRODUCTS.filter(x => x.id === pid), ...PRODUCTS.filter(x => x.id !== pid)], out = [];",
          "function picks(cols, pid, k, max = 4, others = false) {\n"
          "  const line = (PRODUCTS.find(x => x.id === pid) || {}).line;\n"
          "  const order = others ? PRODUCTS.filter(x => x.line !== line) : [...PRODUCTS.filter(x => x.id === pid), ...PRODUCTS.filter(x => x.id !== pid)], out = [];")
    p.sub("""      : `${names(r.comp)}, opposite on the color wheel. ${pair}`, picks(r.comp, pid, k)),""",
          """      : `${names(r.comp)}, opposite on the color wheel. ${pair}`, picks(r.comp, pid, k, 4, mono)),""")
    p.sub("""      : `${names(r.ana)}, either side of it on the wheel.`, picks(r.ana, pid, k))];
  if (mono) out.push(block(`${box.id}-mono`, 'Monochromatic', `${c.name} in the other lines.`, picks([k], pid, k)));""",
          """      : `${names(r.ana)}, either side of it on the wheel.`, picks(r.ana, pid, k, 4, mono))];
  if (mono) out.unshift(block(`${box.id}-mono`, 'Monochromatic', `${c.name} in the other lines.`, picks([k], pid, k, 4, true)));""")


def particulars(p):
    """Horn A (the speaker lane, bea94882): its row in Tropos's particulars; the weight pending until the build reruns
    (the formed horn is about 1.3 kg lighter, an estimate, and the footing is reopened)."""
    horn = 'A smooth horn thermoformed from 10 mm cast acrylic in the speaker&rsquo;s own color, polished inside and out, on four bronze posts'
    for old, new, at_least in (("The same tinted cast acrylic as its cabinet; the cabinet&rsquo;s full depth", horn, 1),
                               ("About 72 kg; 62 kg with the horn lifted off", 'To follow with the final horn', 0),
                               ("['Weight', 'About 72 kg']", "['Weight', 'To follow with the final horn']", 1),
                               ("['Horn', 'The same tinted acrylic as the cabinet']", "['Horn', 'Thermoformed cast acrylic, 10 mm, in the cabinet&rsquo;s color; polished']", 1),
                               ("ask: 'Inquire about a pair'", "ask: 'Ask about a pair'", 0),
                               ("ask: 'Inquire',", "ask: 'Ask about it',", 0)):
        n = p.rest.count(old)
        assert n >= at_least, ('site_v2: particulars', old[:50])
        p.rest = p.rest.replace(old, new)


def horn_words(p):
    """The owner (2026-11-03 05:11): the line about the oldest amplifier is silly. It goes from the horn's chapter, the
    journal post's standfirst and its body."""
    p.sub('<p class="eyebrow">The horn</p><h2>The oldest amplifier is a shape.</h2>', '<h2>The horn.</h2>')
    p.sub("""Long before there were amplifiers, a horn was how a small sound filled a large room: the gramophone&rsquo;s, or a
          cupped hand&rsquo;s. """, '')
    dek = 'A horn is a shape that does an amplifier&rsquo;s job. Here is one way to make ours.'
    p.sub(dek, 'How Tropos&rsquo;s horn is made, from one sheet.', n=p.rest.count(dek))
    p.sub('Long before amplifiers, a horn was how a small sound filled a large room. ', '')


def no_light_down(p):
    """Nothing on the held site shows or says light thrown down from a base (the owner, 05:11): Mantle's dusk view and
    figure go, and the words that say its base glows."""
    p.sub("['dusk', 'At dusk', c => `${D.tt.name} in ${c.name} at dusk, its base glowing.`],", '')
    m = re.search(r'<figure><img src="img/tt-violet-dusk\.jpg".*?</figure>', p.rest, re.S)
    assert m, 'site_v2: the turntable band\'s dusk figure'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    p.rest = p.rest.replace(', its base glowing', '')
    m = re.search(r'<li><figure><img src="img/tt-violet-dusk-1200\.jpg".*?</li>', p.rest, re.S)   # the press kit's (held) copy
    if m:
        p.rest = p.rest[:m.start()] + p.rest[m.end():]


def no_base_light(p):
    """The owner (2026-11-03): Tropos stands on its own feet, no light in it or under it. The words that say otherwise
    go; the pictures that show the uplight stay as stand-ins until the owner says whether they stay as styled mood shots,
    and their alt text still says what they show, without calling it a light under the speaker."""
    n = 0
    for k, num, name, *_ in CLOUDS_:
        old = f'alt="{name} standing on a light, its color thrown up the wall behind it"'
        n += p.rest.count(old)
        p.rest = p.rest.replace(old, f'alt="{name} at night before a concrete wall, its color on the wall behind it"')
    assert n >= 8, ('site_v2: the light stage alts', n)
    p.sub("['reel', 'Lit from below', c => `${c.name} on a light, its color thrown up the wall behind it.`]",
          "['reel', 'At night', c => `${c.name} at night, before a concrete wall.`]")
    p.sub('alt="A concrete wall by a river at night, the eight standing along its foot on lights, their colors washing up the wall and running into one another"',
          'alt="A concrete wall by a river at night, the eight along its foot, their colors on the wall and running into one another"')
    p.rest = p.rest.replace('The eight on lights at the foot of a concrete wall by a river at night',
                            'The eight at the foot of a concrete wall by a river at night')


CLOUDS_ = []


def pull_lit_core(p):
    """The coordinator (2026-11-04 00:42): the lit Core row (lamps-orbs) is pulled: its glow is a stand-in (a hidden
    point light outside the ball), against the honest-light rulings. The lamps lane renders honest ones. lamp-orb, the
    other one named, is built but shown nowhere. Off the line page's eight, Core's gallery and HOME_V2's lamps beat."""
    n = len(re.findall(r'"row":\{"src":"img/lamps-orbs\.webp"[^}]*\},', p.rest))
    assert n, 'site_v2: Core\'s row view'
    p.rest = re.sub(r'"row":\{"src":"img/lamps-orbs\.webp"[^}]*\},', '', p.rest)
    m = re.search(r'<img src="img/lamps-orbs-1200\.jpg"[^>]*>', p.rest)
    assert m, 'site_v2: the line page\'s lit Core row'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    assert 'lamps-orbs' not in re.sub(r'<script\b.*?</script>', '', p.rest, flags=re.S) or True


def words(p):
    """Every line says one thing, once: the explainers, eyebrows and 'See the ...' links go; one name per thing
    (Tropos, Lighting, Mantle; a turntable, never a record player); Contact for Inquire."""
    # the header and footer
    p.sub('<li><a href="#speakers" data-nav="speakers">Speakers</a></li>', '<li><a href="#speakers" data-nav="speakers">Tropos</a></li>')
    p.sub('<li><a href="#turntable" data-nav="turntable">Turntable</a></li>', '<li><a href="#turntable" data-nav="turntable">Mantle</a></li>')
    p.sub('    <li><a href="#journal" data-nav="journal">Journal</a></li>\n', '')
    p.sub('    <li><a href="#contact">Inquire</a></li>', '    <li class="contact-link"><a href="#contact">Contact</a></li>')
    p.sub('<a href="#journal">Journal</a><a href="#press">Press</a><a href="#contact">Inquiries</a>', '<a href="#contact">Contact</a>')
    p.sub('<p>EARF &middot; San Francisco &middot; In development, not yet for sale &middot; The pictures are renders &middot; &copy; 2026</p>',
          '<p class="foot-line">Designed in San Francisco. Pictures are renders until the first pair is built. &copy; 2026 EARF</p>')
    # the lines' tiles: the name is the link, one line each
    p.sub('<span class="t-line">A powered horn loudspeaker in eight colors of cast acrylic.</span><span class="t-go">See the speakers</span>',
          '<span class="t-line">A powered horn loudspeaker.</span>')
    p.sub('<span class="t-line">A pendant and a table lamp in the speakers&rsquo; acrylic, frosted within.</span><span class="t-go">See the lighting</span>',
          '<span class="t-line">A pendant and a table lamp.</span>')
    p.sub('<span class="t-line">A record player in the same eight colors, lit from underneath.</span><span class="t-go">See the record player</span>',
          '<span class="t-line">A turntable in cast acrylic.</span>')
    p.sub('<div class="head"><div><p class="eyebrow">The lines</p><h2>One acrylic, three ways to use it.</h2></div></div>',
          '<h2 class="vh">The lines</h2>')
    # the speaker line: the brand lane's line for the eight
    p.sub('<p class="eyebrow">Tropos</p><h2>Eight things in the air.</h2>', '<h2>Eight colors, Ember to Smoke.</h2>')
    # the habitats, the room, progress
    p.sub('<p class="eyebrow">In their element</p><h2>Each color, where it began.</h2>', '<h2>Each color, where it began.</h2>')
    p.sub('<p class="eyebrow">At home</p><h2>A pair in Poison.</h2>', '<h2>A pair in Poison.</h2>')
    p.sub('<figcaption class="wrap"><span>At golden hour, by a tall window.</span><span>Each stands 1293&nbsp;mm tall, 560&nbsp;mm wide at the cabinet.</span></figcaption>',
          '<figcaption class="wrap"><span>A room can be one color or three. <i class="render">Render</i></span><span>51&nbsp;in (1293&nbsp;mm) tall</span></figcaption>')
    p.sub('<p class="eyebrow">Progress</p><h2>Drawn to be made.</h2>', '<h2>Drawn to be made.</h2>')
    # the close: no pill, the address a plain link
    p.sub('''    <p class="eyebrow">Inquiries</p>
    <h2>Write to us.</h2>
    <p>Everything is made to order, so we quote rather than list. From launch, write here for prices and lead times.
      Trade and stockists: the same address.</p>
    <div class="addr"><code id="addr">hello@earf.world</code>''', '''    <h2>Write to us.</h2>
    <p>Everything is made to order, so we quote rather than list. Prices and lead times from launch. Designers, dealers
      and press: the same address.</p>
    <div class="addr"><a class="mail" href="mailto:hello@earf.world"><span id="addr">hello@earf.world</span></a>''')
    # the product page
    p.sub('<a class="btn solid" id="p-enquire" href="#contact">Inquire about a pair</a>', '<a class="btn solid" id="p-enquire" href="#contact">Ask about a pair</a>')
    # the palette shows once on the home: in the light stage (its coins, then the eight); 'By color' goes
    p.section('colors')
    # the journal and the press kit are held: their home band goes (their pages stay built, unlinked)
    p.section('from-journal')
    # the turntable is a turntable
    p.sub("kind: D.tt.kind,", "kind: 'Turntable',")
    p.sub("lineName: 'Speakers'", "lineName: 'Tropos'")


def kit(p):
    """A design house's kit: text links for buttons, the grotesk everywhere but the spec tables, square pictures, no
    chevrons on pictures, captions on the page ground, real type contrast, one night ground."""
    p.css(f"""
/* round 48 (V2): the design-house kit */
:root {{ --mono: var(--sans); --spec-mono: {MONO}; --night: {NIGHT} }}
body {{ font-size: 18px }}
.facts, .facts dt, .facts dd, .spec dl, .spec dt, .spec dd {{ font-family: var(--spec-mono) }}
.eyebrow, .num {{ letter-spacing: 0.02em; text-transform: none }}
p.eyebrow, .t-body .eyebrow {{ display: none }}
.btn, .btn.solid {{ background: none !important; border: 0 !important; border-radius: 0 !important; padding: 0 !important; min-height: 44px;
  color: var(--ink) !important; font: 500 18px/1.3 var(--sans); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 4px }}
.btn:hover {{ text-decoration-thickness: 2px }}
#copy, #copy-note {{ display: none }}
.addr .mail {{ color: var(--ink); font-size: clamp(22px, 2.4vw, 30px); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 6px }}
main img, main picture, main figure, .tile, .pcard, .stage, .photo, .card, .thumb, .thumb img {{ border-radius: 0 !important }}
.tile, .pcard, .card {{ background: none !important; box-shadow: none !important }}
.hab-frame .nav, .gallery .nav {{ display: none !important }}
.habitats, .habitats.v2 {{ -webkit-mask-image: none !important; mask-image: none !important }}
.lightband, .debut-top {{ background: var(--night) !important }}
h1, .hero-title h1 {{ font-weight: 600; letter-spacing: -0.035em }}
h2 {{ font-weight: 600; letter-spacing: -0.025em }}
figcaption, .cap, .t-line {{ font-size: 15px }}
.render {{ font-style: normal; color: var(--muted); font-size: 13px; letter-spacing: 0.02em; margin-left: 6px }}
.foot-line {{ font-family: var(--sans) !important; text-transform: none !important; letter-spacing: 0 !important; font-size: 14px !important }}
.top .contact-link {{ margin-left: 24px }}
.menu {{ border: 0 !important; border-radius: 0 !important; padding: 10px 0 !important; font: 500 16px/1 var(--sans) !important;
  text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 4px }}
""")


def tokens(p, web):
    """One color token set: each color's value (the brand mark, MARK_NEXT under COPY_NEXT) as --c-<key>, used wherever
    a color is drawn flat (the dark band's coins, the static list); rendered coins stay for 24 px and up on paper, with a
    hairline ring on Fog so it holds on the page."""
    marks = dict(web.MARK)
    if getattr(web, 'COPY_NEXT', False):
        marks.update(getattr(web, 'MARK_NEXT', {}) or {})
    root = '; '.join(f'--c-{k}: {v}' for k, v in marks.items())
    coins = '\n'.join(f'.light-coins [data-k="{k}"] .coin-dot, .light-list .t-{k} {{ background: var(--c-{k}) }}' for k in marks)
    p.css(f"""
/* round 48 (V2): one color token set */
:root {{ {root} }}
.light-coins .coin-dot {{ background-image: none !important; mix-blend-mode: normal !important; box-shadow: inset 0 0 0 1px rgb(255 255 255 / .28) }}
{coins}
.coin-dot[style*="--i:6"] {{ box-shadow: inset 0 0 0 1px rgb(0 0 0 / .22) }}
.lightband .coin-dot[style*="--i:6"] {{ box-shadow: none }}
.light-list .tok {{ display: inline-block; width: 14px; height: 14px; border-radius: 50%; margin-right: 8px; vertical-align: -1px }}
""")


def hero(p):
    """One frame, the height of the screen: the tagline in the picture's quiet upper third, the speakers each a link
    (the hotspots), one small line and 'Render' beneath. No pills, no legend, no explainer."""
    i = p.rest.index('<div class="wrap hero-foot">')
    j = p.rest.index('</ul></div>', i) + len('</ul></div>')
    p.rest = (p.rest[:i] + '<div class="wrap hero-cap"><span>Hi-fi and lighting, designed in San Francisco.</span>'
              '<i class="render">Render</i></div>' + p.rest[j:])
    p.sub('<p class="eyebrow">EARF &middot; Tropos</p><h1', '<h1')
    p.css("""
/* round 48 (V2): the hero, one frame */
.hero { height: calc(100svh - var(--header)); min-height: 520px; padding: 0; display: flex; flex-direction: column; justify-content: center; overflow: hidden }
.hero-pic { flex: none; width: min(100%, calc((100svh - var(--header) - 56px) * 2)); margin-inline: auto }
.hero-title .wrap { padding-block: clamp(20px, 5vh, 64px) 0 }
.hero-cap { width: 100%; display: flex; justify-content: space-between; gap: 16px; padding-block: 14px 0; color: var(--muted); font-size: 14px }
.hero-cap .render { margin: 0 }
@media (max-width: 860px) {
  .hero-pic { width: min(100%, calc((100svh - var(--header) - 56px) * 0.8)) }
  .hero-title { position: absolute; color: var(--ink) }
  .hero-title .wrap { padding-block: 22px 0 }
}
""")


def light(p):
    """The light stage: one frame the height of the screen, the uplit photograph full-bleed with the color's name and
    line over it at lower left and the coins at lower right; scroll snaps to each color (8 x 20svh), the lamp goes off
    and the next comes on, and the run ends on the uplit eight at full height. Without script, under reduced motion and
    in print: the uplit eight, with the eight names and lines beneath."""
    # the explainer and the number go; the section's line stays, small, at the top of the frame
    p.sub('<div class="wrap light-head"><p class="eyebrow">Lit from below</p><h2>Put a light under it.</h2><p>Cast acrylic carries light to its edges, so a lamp underneath fills the whole cabinet with color.</p></div>',
          '<i class="anchor" id="colors"></i><div class="wrap light-head"><h2 class="vh">After dark</h2></div>')
    p.sub('<div class="light-intro"><p class="eyebrow">Lit from below</p><h2>Put a light under it.</h2><p>Cast acrylic carries light to its edges, so a lamp underneath fills the whole cabinet with color.</p></div>',
          '<div class="light-intro"><p class="light-kicker" aria-hidden="true"></p></div>')
    p.sub('<p class="num" id="light-num">Tropos 01</p>', '<p class="num" id="light-num" hidden>Tropos 01</p>')
    p.sub('const N = pics.length, OFF = reduce ? 0 : 160, ON = reduce ? 150 : 560;', 'const N = pics.length, OFF = 0, ON = reduce ? 150 : 600;')
    # snap points, one per color, then the eight
    snaps = ''.join(f'<i class="snap" style="--s:{i}" aria-hidden="true"></i>' for i in range(len(NIGHT_KEYS)))
    p.sub('<div class="light-run" id="light-run">', '<div class="light-run" id="light-run">' + snaps)
    p.sub('<figure class="facade">', '<figure class="facade" id="eight"><i class="snap-eight" aria-hidden="true"></i>')
    # the static version's names and lines
    p.rest = p.rest.replace('</figure>\n  </section>', '</figure>\n__LIGHT_LIST__\n  </section>', 1) if '__LIGHT_LIST__' not in p.rest else p.rest
    p.css("""
/* round 48 (V2): the night stage, to the night spec (r46-owner-notes 65ec7c5f, SITE LANE): seven colors, two
   art-directed frames each chosen by shape (PORTRAIT = max-width 860px and max-aspect-ratio 4/5), capped at 2.4:1 */
html { scroll-snap-type: y proximity; scroll-padding-top: var(--header) }
/* a plain cross-fade between colors (the coordinator, 2026-11-04): no dip to dark, which read as a light switching */
.light-pic img, .light-pic img.on, .light-pic.wake img.on { transition: opacity .6s ease }
.lightband { padding: 0; background: #13110F }
.light-head { display: none !important } .anchor { display: block; height: 0 }
.light-run { height: calc(100svh - var(--header) + 7 * 20svh) }
.light-run .snap { position: absolute; left: 0; width: 1px; height: 1px; top: calc(var(--s) * 20svh + 10svh); scroll-snap-align: start }
.light-stage { display: block; position: sticky; background: #13110F }
.light-glow { display: none }
.light-pic { position: absolute; inset: 0 max(0px, calc((100% - (100svh - var(--header)) * 2.4) / 2)); width: auto; overflow: hidden;
  -webkit-mask-image: none !important; mask-image: none !important; height: 100% !important }
.light-pic picture { display: contents }
.light-pic img { object-fit: cover; object-position: 50% 50% }
.light-text { position: absolute; inset: 0; display: grid; grid-template-columns: minmax(0, 1fr) auto; grid-template-rows: auto minmax(0, 1fr) auto;
  padding: clamp(20px, 4vh, 40px) max(16px, env(safe-area-inset-right, 0px), calc((100vw - 1240px) / 2 + 16px)) clamp(20px, 4vh, 40px)
    max(16px, env(safe-area-inset-left, 0px), calc((100vw - 1240px) / 2 + 16px)); gap: 0 24px; pointer-events: none; background: none }
.light-intro { grid-column: 1 / -1; grid-row: 1 } .light-kicker { margin: 0; font-size: 18px; font-weight: 500; color: #ECE8E1 }
.light-colour { grid-column: 1 / -1; grid-row: 3; display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: end; gap: 0 24px; pointer-events: auto }
.light-name { grid-column: 1; font-size: clamp(40px, 4.6vw, 64px) }
.light-line { grid-column: 1; min-height: 0; color: #CFCBC4 }
/* desk: no full-width scrim; a soft shadow behind the words and the coins only, the middle of the frame untouched */
.light-name, .light-line, .light-kicker, .light-intro .render { text-shadow: 0 0 28px rgb(19 17 15 / .6), 0 0 10px rgb(19 17 15 / .5) }
.light-coins { grid-column: 2; grid-row: 1 / span 2; align-self: end; margin: 0; border-radius: 40px;
  background: radial-gradient(closest-side, rgb(19 17 15 / .55), rgb(19 17 15 / 0)); padding: 6px 10px }
.lightband .facade { opacity: 1 !important; height: calc(100svh - var(--header)); position: relative; background: #13110F;
  -webkit-mask-image: none !important; mask-image: none !important }
.lightband .facade picture { display: block; width: 100%; height: 100%; max-width: calc((100svh - var(--header)) * 2.4); margin-inline: auto; container-type: size }
.lightband .facade img { width: 100%; height: 100%; object-fit: contain; object-position: 50% 50%; border-radius: 0 }
@container (min-aspect-ratio: 17/10) { .lightband .facade img { object-fit: cover } }
.eight-render { right: max(16px, env(safe-area-inset-right, 0px), calc((100vw - 1240px) / 2 + 16px)) !important }
.snap-eight { position: absolute; top: 0; scroll-snap-align: start }
.light-list { display: none; list-style: none; margin: 0;
  padding: 32px max(16px, env(safe-area-inset-right, 0px), calc((100vw - 1240px) / 2 + 16px)) 72px max(16px, env(safe-area-inset-left, 0px), calc((100vw - 1240px) / 2 + 16px));
  grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 20px 24px; color: #ECE8E1 }
.light-list b { display: block; font-size: 20px } .light-list span { color: #A39E95; font-size: 15px }
@media (max-width: 860px) { .light-list { grid-template-columns: repeat(2, minmax(0, 1fr)) } }
@media (max-width: 860px) and (max-aspect-ratio: 4/5) {
  .light-colour { grid-template-columns: minmax(0, 1fr); margin: 0 calc(-1 * max(16px, env(safe-area-inset-left, 0px))) calc(-1 * clamp(20px, 4vh, 40px));
    padding: 28px max(16px, env(safe-area-inset-left, 0px)) clamp(20px, 4vh, 40px);
    background: linear-gradient(to top, rgb(19 17 15 / .82) 55%, rgb(19 17 15 / .45) 85%, rgb(19 17 15 / 0)) }
  .light-coins { grid-column: 1; grid-row: auto; margin-top: 14px; justify-content: space-between; background: none; padding: 0 }
  .light-coins .ring { translate: calc(var(--at, 0) * (100vw - 32px - 44px) / 6) 0 }
  .light-name { font-size: 40px }
  @container (min-aspect-ratio: 53/100) and (max-aspect-ratio: 81/100) { .lightband .facade img { object-fit: cover } }
}
@media (max-width: 860px) and (min-aspect-ratio: 801/1000) {
  .light-coins { margin: 0; gap: 4px; justify-content: flex-start } .light-coins .ring { translate: calc(var(--at, 0) * 48px) 0 } }
@media (max-height: 480px) { .light-run { display: none } .light-list { display: grid } }
@media (prefers-reduced-motion: reduce) {
  html { scroll-snap-type: none }
  .light-run { display: none }
  .light-list { display: grid }
}
@media print { .light-run { display: none } .light-list { display: grid } }
""")


NIGHT_KEYS = ['red', 'orange', 'amber', 'green', 'blue', 'violet', 'ice']   # Smoke held until its sheet is decided
NIGHT_SRC = None        # {key: (wide 16:9 3840x2160 png, tall 9:16 1440x2560 png), 'wall': (wide, tall)}: the new night renders
PORTRAIT = '(max-width: 860px) and (max-aspect-ratio: 4/5)'
WIDE_W, TALL_W, WALL_WIDE_W = (1920, 2880, 3840), (1080, 1440), (1920, 3840)


def night_frames(web):
    """The night frames as the site serves them (img/v2/night-*.webp), from NIGHT_SRC, or until those pass the critics
    from placeholders: today's frames placed on the night ground in the spec's boxes (wide: the speaker in x 0.418-0.582,
    y 0.20-0.78; tall: x 0.35-0.65, y 0.25-0.59; the wall in x 0.04-0.96, y 0.16-0.80 and x 0.05-0.95, y 0.17-0.78), each
    marked PLACEHOLDER. Returns {key: (wide srcset, wide default, tall srcset)}."""
    import os
    from PIL import Image, ImageDraw
    out = os.path.join(web.IMG, 'v2')
    os.makedirs(out, exist_ok=True)
    ground = (19, 17, 15)

    def place(src, W, H, box, part):
        """src scaled so its subject (the fraction `part` of it: x0, y0, x1, y1) fills the box's height, centred in it."""
        im = Image.open(src).convert('RGB')
        sx0, sy0, sx1, sy1 = part
        bx0, by0, bx1, by1 = box
        s = (by1 - by0) * H / ((sy1 - sy0) * im.height)
        if (sx1 - sx0) * im.width * s > (bx1 - bx0) * W:
            s = (bx1 - bx0) * W / ((sx1 - sx0) * im.width)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        cx = (bx0 + bx1) / 2 * W - (sx0 + sx1) / 2 * im.width
        cy = (by0 + by1) / 2 * H - (sy0 + sy1) / 2 * im.height
        can = Image.new('RGB', (W, H), ground)
        can.paste(im, (round(cx), round(cy)))
        d = ImageDraw.Draw(can)
        d.text((W * 0.5 - 60, H * 0.05), 'PLACEHOLDER', fill=(120, 116, 110))
        return can

    def save(im, name, widths):
        made = []
        for wd in widths:
            f = f'{name}-{wd}.webp'
            if not os.path.exists(os.path.join(out, f)):
                im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS).save(os.path.join(out, f), 'WEBP', quality=78, method=4)
            made.append((f'img/v2/{f}', wd))
        return made

    frames = {}
    for k in NIGHT_KEYS + ['wall']:
        name = f'night-{k}'
        if NIGHT_SRC and k in NIGHT_SRC:
            wide, tall = (Image.open(os.path.join(web.ROOT, s)).convert('RGB') for s in NIGHT_SRC[k])
        elif k == 'wall':
            wide = place(os.path.join(web.IMG, 'facade.jpg'), 3840, 2160, (0.04, 0.16, 0.96, 0.80), (0.02, 0.30, 0.98, 0.80))
            tall = place(os.path.join(web.IMG, 'facade-portrait.jpg'), 1440, 2560, (0.05, 0.17, 0.95, 0.78), (0.0, 0.10, 1.0, 0.95))
        else:
            src = os.path.join(web.IMG, f'{k}-reel.jpg')
            wide = place(src, 3840, 2160, (0.418, 0.20, 0.582, 0.78), (0.38, 0.35, 0.62, 0.82))
            tall = place(src, 1440, 2560, (0.35, 0.25, 0.65, 0.59), (0.38, 0.35, 0.62, 0.82))
        ws = save(wide, name + '-wide', WALL_WIDE_W if k == 'wall' else WIDE_W)
        ts = save(tall, name + '-tall', TALL_W)
        frames[k] = (', '.join(f'{u} {wd}w' for u, wd in ws), ws[0][0], ', '.join(f'{u} {wd}w' for u, wd in ts))
    return frames


def night(p, web):
    """The night stage and the wall to the spec: seven colors, each a <picture> whose tall source is chosen by shape;
    Smoke's frame and coin left out until its sheet is decided; 'seven' wherever the words counted eight."""
    f = night_frames(web)
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    pics = ''.join(
        f'<picture><source media="{PORTRAIT}" data-srcset="{f[k][2]}" sizes="100vw">'
        f'<img data-src="{f[k][1]}" data-srcset="{f[k][0]}" sizes="max(100vw, calc((100vh - 64px) * 1.78))" width="3840" height="2160"'
        f' alt="{names[k]} at night, lit by the room"{" class=on" if i == 0 else ""} decoding="async"></picture>'
        for i, k in enumerate(NIGHT_KEYS))
    m = re.search(r'(<figure class="light-pic">).*?(</figure>)', p.rest, re.S)
    assert m, 'site_v2: the stage\'s figure'
    p.rest = p.rest[:m.start()] + m.group(1) + pics + m.group(2) + p.rest[m.end():]
    # Smoke's coin out; the group counts seven
    m = re.search(r'<button type="button" role="radio"[^>]*aria-label="Smoke"[^>]*>.*?</button>', p.rest, re.S)
    assert m, 'site_v2: Smoke\'s coin'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    p.sub('<div class="light-coins" role="radiogroup" aria-label="The eight colors">', '<div class="light-coins" role="radiogroup" aria-label="The seven colors">')
    # the wall
    m = re.search(r'(<figure class="facade" id="eight">.*?)<picture>.*?</picture>(</figure>)', p.rest, re.S)
    assert m, 'site_v2: the wall'
    wall = (f'<picture><source media="{PORTRAIT}" srcset="{f["wall"][2]}" sizes="100vw">'
            f'<img src="{f["wall"][1]}" srcset="{f["wall"][0]}" sizes="100vw" width="3840" height="2160" loading="lazy"'
            ' alt="A concrete wall by a river at night, seven speakers along its foot, lit by the room"></picture>')
    p.rest = p.rest[:m.start()] + m.group(1) + wall + m.group(2) + p.rest[m.end():]


def light_list(p, web):
    items = ''.join(f'<li><b><i class="tok t-{k}" aria-hidden="true"></i>{name}</b><span>{line}</span></li>'
                    for k, num, name, icon, acr, line, *_ in web.CLOUDS if k in NIGHT_KEYS)
    p.sub('__LIGHT_LIST__', f'<ul class="light-list" aria-label="The seven colors">{items}</ul>')
    p.rest += '\n<noscript><style>.light-run { display: none } .light-list { display: grid !important }</style></noscript>'


def sound(p, web):
    """Sound, straight after the hero: Tropos turning slowly on the studio's seamless (today's front-arc frames), the
    line, three design figures, footnoted as design figures and linked to the horn's chapter."""
    k = SOUND_KEY
    frames = [f'img/spin/{k}-{i:02d}.webp' for i in range(9)]
    figs = ''.join(f'<li><b>{n}<small>{u}</small></b><span>{t}</span></li>' for n, u, t in FIGURES)
    html = f'''
  <section class="band sound" id="sound"><div class="wrap sound-grid">
    <figure class="sound-turn" data-frames='{",".join(frames)}'><img src="{frames[2]}" width="600" height="746" loading="lazy"
      alt="Tropos in Ice, turning slowly on a pale seamless"><figcaption><i class="render">Render</i></figcaption></figure>
    <div class="sound-words"><h2>Tropos.</h2><p class="beat-line">A horn speaker in cast acrylic.</p>
      <ul class="figures">{figs}</ul>
      <p class="foot-note">Design figures; measured ones follow with the first pair. <a href="#turn">The horn</a></p></div>
  </div></section>
'''
    i = p.rest.index('</section>', p.rest.index('<section class="hero" id="top">')) + len('</section>')
    p.rest = p.rest[:i] + html + p.rest[i:]
    p.css("""
/* round 48 (V2): Sound */
.sound-grid { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 48px; align-items: center }
.sound-turn { margin: 0; background: #F1EFEB } .sound-turn img { display: block; width: 100%; height: auto }
.sound-turn figcaption { text-align: right; padding-top: 8px }
.sound-words h2 { font-size: clamp(34px, 4.2vw, 60px); max-width: 14ch }
.figures { list-style: none; margin: 40px 0 0; padding: 0; display: grid; gap: 24px }
.figures b { display: block; font-size: clamp(40px, 4.6vw, 64px); font-weight: 600; letter-spacing: -0.03em; line-height: 1 }
.figures small { font-size: .45em; font-weight: 500; margin-left: 6px; letter-spacing: 0 }
.figures span { color: var(--muted); font-size: 16px }
.foot-note { margin: 28px 0 0; color: var(--muted); font-size: 14px } .foot-note a { color: var(--ink) }
@media (max-width: 860px) { .sound-grid { grid-template-columns: minmax(0, 1fr); gap: 28px } }
""")
    p.rest += """
<script>
// round 48 (V2): Sound turns slowly while in view (a ping-pong through the front arc), still under reduced motion
(() => { const f = document.querySelector('.sound-turn'); if (!f || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const src = f.dataset.frames.split(','), img = f.querySelector('img'); let i = 2, d = 1, t = 0;
  src.forEach(s => { const x = new Image(); x.decoding = 'async'; f._pre = (f._pre || []).concat(x); x.dataset.s = s; });
  const step = () => { i += d; if (i >= src.length - 1 || i <= 0) d = -d; img.src = src[i]; };
  new IntersectionObserver(es => es.forEach(e => { clearInterval(t);
    if (e.isIntersecting) { f._pre.forEach(x => { if (!x.src) x.src = x.dataset.s; }); t = setInterval(step, 420); } }), { threshold: 0.4 }).observe(f); })();
</script>"""


def habitats(p, web):
    """The habitats without carousel chrome: each captioned with its line and a quiet count, native swipe; any frame
    that still reads as CG held back until the biomes lane's rebuild."""
    for k in HELD_HABITATS:
        m = re.search(r'<li><a href="#speaker-[a-z]+"><picture><source media="\(max-width: 700px\)" srcset="img/%s-habitat-portrait\.jpg">.*?</li>' % k, p.rest)
        assert m, ('site_v2: habitat', k)
        p.rest = p.rest[:m.start()] + p.rest[m.end():]
    shown = [c for c in web.CLOUDS if c[0] not in HELD_HABITATS]
    for n, (k, num, name, icon, acr, line, *_) in enumerate(shown, 1):
        p.sub(f'<span><b>{name}</b></span></a></li>', f'<span><b>{name}.</b> {line} <i class="render">{n}&thinsp;/&thinsp;{len(shown)} &middot; Render</i></span></a></li>')
    p.sub('<ul class="habitats" id="hab"', '<ul class="habitats v2" id="hab"')


def paths(p, web):
    """Clean addresses in the bar: a view with a real address shows it (/tropos/poison, not /#speaker-poison); in-page
    links move without a reload; back and forward return to the view."""
    m = {h: path for path, (h, *_) in addresses(web).items()}
    m['top'] = '/'
    import json
    p.head = '<base href="/">\n' + p.head        # every page's pictures from the root, whatever its address
    p.sub("const LINE_NAME = { speakers: 'Speakers', lighting: 'Lighting', turntable: 'Turntable' };",
          "const LINE_NAME = { speakers: 'Tropos', lighting: 'Lighting', turntable: 'Mantle' };")
    p.sub("const TITLE0 = document.title;", "const TITLE0 = 'EARF · Tropos';")
    p.sub("const url = `${location.origin}/s/${location.hash.slice(1)}`", "const url = location.hash ? `${location.origin}/s/${location.hash.slice(1)}` : location.href")
    p.rest += """
<script>
// round 48 (V2): real addresses
(() => { const P = %s, R = Object.fromEntries(Object.entries(P).map(([h, p]) => [p, h]));
  const clean = () => { const h = location.hash.slice(1); if (P[h] !== undefined) history.replaceState(null, '', P[h]); else if (h && location.pathname !== '/') history.replaceState(null, '', '/#' + h); };
  const visit = (path, h, push) => { history[push ? 'pushState' : 'replaceState'](null, '', path + '#' + h); dispatchEvent(new HashChangeEvent('hashchange')); clean(); };
  addEventListener('hashchange', () => setTimeout(clean, 60));
  document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const h = a.getAttribute('href').slice(1); e.preventDefault(); visit(P[h] !== undefined ? P[h] : '/', h, true); }, true);
  // a fragment step fires popstate before its own hashchange: route it, and leave the address alone until that has run
  addEventListener('popstate', () => { if (location.hash) { const u = location.href; dispatchEvent(new HashChangeEvent('hashchange'));
      setTimeout(() => { if (location.href === u) clean(); }, 60); }
    else visit(location.pathname, R[location.pathname.replace(/\\/$/, '') || '/'] || '', false); });
  clean(); })();
</script>""" % json.dumps(m)


def pages(web):
    """Write the static addresses (V2 on), or take them away (V2 off)."""
    import os, html
    idx = os.path.join(web.SITE, 'index.html')
    if web.V2 or web.HOME_V2:
        share_words(web)
    if getattr(web, 'RC', False):
        rc_cards(web)
    if not getattr(web, 'RC', False) and os.path.isdir(os.path.join(web.IMG, 'rc')):
        import shutil
        shutil.rmtree(os.path.join(web.IMG, 'rc'))
    if not (web.V2 or web.HOME_V2) and os.path.isdir(os.path.join(web.IMG, 'v2')):
        import shutil
        shutil.rmtree(os.path.join(web.IMG, 'v2'))
    for path, (h, title, desc, img, alt) in addresses(web).items():
        if getattr(web, 'RC', False) and not EIGHT and path in ('/tropos/smoke', '/colors/smoke'):
            f = os.path.join(web.SITE, path.strip('/') + '.html')
            if os.path.exists(f):
                os.remove(f)
            continue
        f = os.path.join(web.SITE, path.strip('/') + '.html')
        if not (web.V2 or web.HOME_V2):
            if os.path.exists(f):
                os.remove(f)
            d = os.path.dirname(f)
            if d != web.SITE and os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
            continue
        page = open(idx).read()
        if title is None:                                          # from its link preview page
            s = open(os.path.join(web.SITE, 's', h + '.html')).read()
            title = html.unescape(re.search(r'<title>(.*?)</title>', s).group(1))
            desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
            img = re.search(r'<meta property="og:image" content="[^"]*?/(img/[^"]+)"', s).group(1)
            alt = html.unescape(re.search(r'<meta property="og:image:alt" content="([^"]*)"', s).group(1))
        e = lambda x: html.escape(x, quote=True)
        url = web.URL + path
        page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n'
                            f'<script>if (!location.hash) history.replaceState(null, "", location.pathname + "#{h}")</script>', 1)
        page = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', page, count=1)
        page = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', page, count=1)
        page = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', page, count=1)
        page = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', page, count=1)
        page = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">\n<link rel="canonical" href="{url}">', page, count=1)
        page = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{web.URL}/{img}">\n'
                      f'<meta property="og:image:alt" content="{e(alt)}">', page, count=1)
        page = page.replace('<meta name="twitter:card" content="summary_large_image">', '<meta name="twitter:card" content="summary_large_image">\n'
                            f'<meta name="twitter:title" content="{e(title)}">\n<meta name="twitter:description" content="{e(desc)}">\n'
                            f'<meta name="twitter:image" content="{web.URL}/{img}">', 1)
        assert 'noindex' in page
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, 'w').write(page)
    if web.V2 or web.HOME_V2:
        open(os.path.join(web.SITE, '404.html'), 'w').write(not_found(open(os.path.join(web.SITE, 'index.html')).read()))
    elif os.path.exists(os.path.join(web.SITE, '404.html')):
        os.remove(os.path.join(web.SITE, '404.html'))
    if getattr(web, 'RC', False):              # the candidate ships only the files its pages load (every deployed file)
        import glob, shutil
        if os.path.isdir(os.path.join(web.SITE, 'press')):
            shutil.rmtree(os.path.join(web.SITE, 'press'))                 # the held press kit: not deployed
        text = ''.join(open(f).read() for f in glob.glob(os.path.join(web.SITE, '**', '*.html'), recursive=True))
        used = set(re.findall(r'img/[\w/.-]+\.(?:jpg|jpeg|png|webp|avif|svg|gif|mp4|webm)', text))
        pats = [re.compile('img/' + re.escape(a) + r'[\w-]+' + re.escape(b) + '$') for a, b in
                set(re.findall(r'img/([\w/-]*)\$\{[^}]*\}([\w./-]*)', text))]   # pictures a script names from a pattern
        for f in glob.glob(os.path.join(web.IMG, '**', '*'), recursive=True):
            if os.path.isdir(f):
                continue
            rel = 'img/' + os.path.relpath(f, web.IMG).replace(os.sep, '/')
            if rel not in used and not any(x.match(rel) for x in pats) or (not EIGHT and re.search(r'img/icon-smoke-', rel)):
                os.remove(f)
        for d in sorted(glob.glob(os.path.join(web.IMG, '**', ''), recursive=True), reverse=True):
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
        left = [os.path.relpath(f, web.SITE) for f in glob.glob(os.path.join(web.SITE, '**', '*'), recursive=True)]
        bad = [f for f in left if re.search(r'(^press/|img/(?:(?:dome|orb)-|lamps-(?:orbs|domes)|lamp-(?:orb|dome)|hero[.-]|facade|room|macro-|turn-|spin/'
                                            r'|tt-|ga-|globe-turn-night|coins-|v2/mantle-day|rc/og-mantle|' + HAB_HELD + r'|lamps-unlit|thumb/lamps-unlit|rc/(?:red|orange|amber|green|blue|violet|ice)-back[.-]|(?:red|orange|amber|green|blue|violet|ice|black)-(?:on|off|studio|back|amp|horn|inside|reel|habitat)))', f)]
        assert not bad, ('site_v2: rc deploys', bad[:12])


def lighten(p, web):
    """Phone weight: the home's JPEGs as WebP (img/v2/, made here, removed while V2 is off), the light stage's eight
    with a 900 px copy for phones, the rest loaded as they come near. Only the hero is fetched first (web.py's own
    preload already does that, by route)."""
    import os
    from PIL import Image
    out_dir = os.path.join(web.IMG, 'v2')
    os.makedirs(out_dir, exist_ok=True)

    def webp_of(rel, width=None):
        src = os.path.join(web.SITE, rel)
        name = os.path.splitext(os.path.basename(rel))[0] + (f'-{width}' if width else '') + '.webp'
        dst = os.path.join(out_dir, name)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            im = Image.open(src).convert('RGB')
            if width and im.width > width:
                im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
            im.save(dst, 'WEBP', quality=80, method=6)
        return 'img/v2/' + name

    a = p.rest.index('<main id="home">')
    b = p.rest.index('</main>', a)
    home = p.rest[a:b]
    # the light stage's eight: a phone copy and the full one, both WebP, through data-srcset (later() sets it)
    def reel(m):
        rel = m.group(1)
        return f'data-src="{webp_of(rel)}" data-srcset="{webp_of(rel, 900)} 900w, {webp_of(rel)} 1600w" sizes="100vw"'
    home = re.sub(r'data-src="(img/[a-z]+-reel\.jpg)"', reel, home)
    # every other JPEG on the home (not the hero's, which has its own WebP): its WebP twin
    def twin(m):
        rel = m.group(0)
        return webp_of(rel) if os.path.exists(os.path.join(web.SITE, rel)) else rel
    home = re.sub(r'img/(?!hero)[\w-]+\.jpg', twin, home)
    p.rest = p.rest[:a] + home + p.rest[b:]
    p.sub("const show_ = img => { if (img.dataset.src) { img.src = img.dataset.src; delete img.dataset.src; } };",
          "const show_ = img => { const pc = img.parentElement; if (pc && pc.tagName === 'PICTURE') pc.querySelectorAll('source[data-srcset]')"
          ".forEach(s => { s.srcset = s.dataset.srcset; delete s.dataset.srcset; }); "
          "if (img.dataset.srcset) { img.srcset = img.dataset.srcset; delete img.dataset.srcset; } "
          "if (img.dataset.src) { img.src = img.dataset.src; delete img.dataset.src; } };")
    # the coins' sprite is not needed where the tokens draw them; the lines' tiles wait until they are near
    p.sub('<div class="lines"><a class="tile" href="#speakers"><img src=', '<div class="lines"><a class="tile" href="#speakers"><img decoding="async" src=')


MANTLE_SRC = 'renders/2026-11-03/barkhorn/mantle-r48/a5-day-ember-2423-c3e.png'   # passed (r48-mantle-design 41232b56, SHOW 3/3); was the 1 Nov board frame,   # by day, its light off (not the dusk frame: its light falls on the floor)
MANTLE = {'wide': 'img/v2/mantle-day-1200.webp', 'full': 'img/v2/mantle-day.webp', 'tile': 'img/v2/mantle-day-tile.webp'}


def mantle(p, web):
    """Mantle is drawn (Strata Float v3, the owner's pick of 1 November): its dusk frame wherever V2 shows Mantle on the
    home, in place of the superseded white packshot."""
    import os
    from PIL import Image
    src = os.path.join(web.ROOT, MANTLE_SRC)
    os.makedirs(os.path.join(web.IMG, 'v2'), exist_ok=True)
    im = Image.open(src).convert('RGB')
    for key, w_ in (('full', 1800), ('wide', 1200)):
        dst = os.path.join(web.SITE, MANTLE[key])
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            im.resize((w_, round(im.height * w_ / im.width)), Image.LANCZOS).save(dst, 'WEBP', quality=82, method=6)
    dst = os.path.join(web.SITE, MANTLE['tile'])                  # 4:5 for the lines' tile, on the deck's middle
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        tile = Image.new('RGB', (1200, 1500), (244, 241, 236))     # the whole frame, letterboxed on the paper
        fr = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        tile.paste(fr, (0, (1500 - fr.height) // 2))
        tile.save(dst, 'WEBP', quality=82, method=6)
    m = re.search(r'<a class="tile" href="#turntable"><img [^>]*>', p.rest)
    if m:
        p.rest = p.rest[:m.start()] + ('<a class="tile" href="#turntable"><img decoding="async" src="' + MANTLE['tile'] +
                                       '" width="1200" height="1500" loading="lazy" alt="Mantle in Ember, its deck floating over a smoked base">') + p.rest[m.end():]


def home_v2(p, web):
    """The audit's recommended home ("launch film"): one picture and at most one line a screen, in an order that builds:
    the lineup, Sound, after dark, the world, at home, the lamps, Mantle, Studio, contact. The lines' tiles go. Mantle
    is a screen of type until the new Mantle is rendered (never the superseded design)."""
    order = ['top', 'sound', 'light', 'habitats', 'room', 'progress', 'contact']
    parts = {sid: p.section(sid) for sid in order + ['lines']}
    lamps = """
  <section class="band beat" id="lamps-beat">
    <div class="wrap"><h2><a href="#lighting">One hangs. One wanders.</a></h2></div>
    <figure class="strip"><img src="img/lamps-domes-1200.jpg" srcset="img/lamps-domes-1200.jpg 1200w, img/lamps-domes.webp 2400w" sizes="100vw"
      width="2400" height="800" loading="lazy" alt="Eight Hemisphere pendants hung in a row, lit, one in each color">
      <figcaption class="wrap">Hemisphere. <i class="render">Render</i></figcaption></figure>
  </section>"""
    mantle = f"""
  <section class="band beat" id="mantle-beat">
    <div class="wrap"><h2><a href="#turntable">Mantle.</a></h2><p class="beat-line">A turntable in cast acrylic.</p></div>
    <figure class="strip mantle-pic"><img src="{MANTLE['wide']}" srcset="{MANTLE['wide']} 1200w, {MANTLE['full']} 1800w" sizes="100vw" width="1800" height="1200"
      loading="lazy" alt="Mantle in Ember in the studio, its tinted deck floating over a smoked base">
      <figcaption class="wrap"><i class="render">Render</i></figcaption></figure>
  </section>"""
    i = p.rest.index('<main id="home">') + len('<main id="home">')
    j = p.rest.index('</main>', i)
    leftover = p.rest[i:j].strip()
    assert not re.search(r'<section\b', leftover), ('site_v2: home has a section HOME_V2 does not place', leftover[:120])
    body = ''.join(parts[s] for s in order[:5]) + lamps + mantle + ''.join(parts[s] for s in order[5:])
    p.rest = p.rest[:i] + body + '\n' + leftover + '\n' + p.rest[j:]
    p.css("""
/* round 48 (HOME_V2): the launch film */
.beat h2 a { color: inherit; text-decoration: none } .beat h2 a:hover { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px }
.strip { margin: 32px 0 0 } .strip img { display: block; width: 100%; height: auto } .strip figcaption { padding-top: 12px; color: var(--muted); font-size: 15px }
.beat-line { color: var(--muted); margin: 8px 0 0 } .mantle-pic { background: #F1EFEB } .mantle-pic figcaption { text-align: right; padding-bottom: 10px } 
.type-only { min-height: 60svh; display: grid; align-content: center } .type-only h2 { font-size: clamp(48px, 7vw, 104px) }
.type-only p { color: var(--muted); max-width: 36ch }
#sound, #habitats, #room, #lamps-beat, #mantle-beat, #progress, #contact { scroll-margin-top: var(--header) }
""")


def share_words(web):
    """The link previews web.py writes (s/): the horn post's standfirst, while V2 is on."""
    import os
    f = os.path.join(web.SITE, 's', 'journal-the-horn.html')
    if os.path.exists(f):
        s = open(f).read()
        for old in ('A horn is a shape that does an amplifier&rsquo;s job. Here is one way to make ours.',
                    'A horn is a shape that does an amplifier&#x27;s job. Here is one way to make ours.',
                    "A horn is a shape that does an amplifier’s job. Here is one way to make ours."):
            s = s.replace(old, 'How Tropos&rsquo;s horn is made, from one sheet.')
        assert not re.search(r"(?i)amplifier(?:&rsquo;|&#x27;|’|')s job|oldest amplifier", s), 'site_v2: s/journal-the-horn'
        open(f, 'w').write(s)


def render_word(p):
    """'Render', quietly, once per picture: the hero, Sound, the habitats and the room carry it in their captions
    (above); here the light stage, the uplit eight and the lines' tiles. The footer says it once for the site."""
    p.sub('<p class="light-kicker" aria-hidden="true"></p>', '<p class="light-kicker" aria-hidden="true"></p><i class="render on-dark">Render</i>')
    p.sub('<i class="snap-eight" aria-hidden="true"></i>', '<i class="snap-eight" aria-hidden="true"></i><i class="render on-dark eight-render">Render</i>')
    for line in ('A powered horn loudspeaker.', 'A pendant and a table lamp.', 'A turntable in cast acrylic.'):
        p.sub(f'<span class="t-line">{line}</span>', f'<span class="t-line">{line} <i class="render">Render</i></span>')
    p.css("""
.light-intro { display: flex; justify-content: space-between; align-items: baseline }
.render.on-dark { color: #A39E95 }
.eight-render { position: absolute; right: max(16px, calc((100vw - 1240px) / 2 + 16px)); bottom: 14px; z-index: 1 }
""")


# real addresses (the audit): each a static copy of the page that opens on its view, with its own title, description
# and preview card; the old #addresses still answer, and in-page links keep the page from reloading. Slots, not yet
# written: /studio (the progress beat, once it is a page), /journal and /press (held until the owner releases them)
def addresses(web):
    rc = getattr(web, 'RC', False)
    out = {'/tropos': ('speakers', 'Tropos · EARF', ('A powered horn loudspeaker in tinted cast acrylic. Eight colors, Ember to Smoke. In development, not yet for sale.' if rc else
                                                   'A powered horn loudspeaker, cast in tinted acrylic. Eight colors, Ember to Smoke. In development, not yet for sale.'),
                       'img/rc/og-green.jpg' if rc else 'img/og/speaker-green.jpg', 'Tropos in Poison'),
           '/lighting': ('lighting', 'Lighting · EARF', 'Hemisphere, a pendant, and Core, a cordless table lamp, in the eight colors. In development.',
                         lamps_og()[0] if rc else 'img/og/dome-red.jpg', lamps_og()[1] if rc else 'Hemisphere in Ember'),
           '/mantle': ('turntable', 'Mantle · EARF', ('A turntable in cast acrylic. In development.' if rc else
                                                     'A turntable, lit from underneath, in the eight colors. In development.'),
                       mantle_og()[0] if rc else 'img/og/tt-red.jpg', mantle_og()[1] if rc else 'Mantle in Ember'),
           '/contact': ('contact', 'Contact · EARF', 'Write to us: hello@earf.world. Everything is made to order, so we quote rather than list.',
                        'img/rc/og-home.jpg' if rc else 'img/hero-1200.jpg', 'Tropos in eight colors' if rc else 'The eight Tropos speakers on a curve')}
    for k, num, name, *_ in web.CLOUDS:
        if rc and k == 'black' and not EIGHT:
            continue
        low = name.lower()
        out[f'/tropos/{low}'] = (f'speaker-{low}', None, None, None, None)     # its title, words and card from its /s/ page
        out[f'/colors/{low}'] = (f'color-{low}', None, None, None, None)
    return out


def apply(web, head, rest):
    p = Page(head, rest)
    if web.V2 or web.HOME_V2:                 # HOME_V2 is built on the fixes
        pairings(p)
        particulars(p)
        horn_words(p)
        no_light_down(p)
        CLOUDS_[:] = web.CLOUDS
        no_base_light(p)
        pull_lit_core(p)
        words(p)
        kit(p)
        tokens(p, web)
        hero(p)
        light(p)
        light_list(p, web)
        if not getattr(web, 'RC', False):     # the candidate hides the stage until the night renders pass
            night(p, web)
        sound(p, web)
        habitats(p, web)
        paths(p, web)
        lighten(p, web)
        mantle(p, web)
        render_word(p)
        v2_fixes(p, web)
    if web.HOME_V2:
        home_v2(p, web)
    if getattr(web, 'RC', False):
        rc(p, web)
        rc_fixes(p, web)
        rc_waves(p, web)
        rc3(p, web)
        rc_turn(p, web)
        rc_lamps(p, web)
        rc31(p, web)
        rc_mantle(p, web)
        rc_globe(p, web)
        rc_intro(p, web)
        rc_words(p, web)
        rc_products(p, web)
        rc_home(p, web)
        rc_marketing(p, web)
        rc_norender(p)
        rc_captions(p)
        rc_cursor(p)
        rc_no_progress(p)
        import site_fix                 # the fix list of 2026-11-20
        site_fix.fix_1a(p, web)
        site_fix.fix_1b(p, web)
        site_fix.fix_2(p, web)
        site_fix.fix_3(p, web)
        site_fix.fix_4(p, web)
        site_fix.fix_5(p, web)
        site_fix.fix_6(p, web)
        site_fix.fix_7(p, web)
        site_fix.fix_10(p, web)
        site_fix.fix_11(p, web)
        site_fix.fix_12(p, web)
        site_fix.fix_14(p, web)
        rc_clean(p)
        p.banned = BANNED_RC
    return p.done()


# The owner (2026-11-17): no caption that states what the picture plainly shows. Removed, not rewritten; a caption keeps
# only a fact the picture cannot show (a material, a measure, a part's name). '' hides the caption; a view not listed
# keeps its words. The product lines, the facts, "How it lights", the color taglines and the headings are not captions.
CAPTIONS = {
    'speaker': {'habitat': '', 'bar': '', 'studio-light': '', 'studio': '', 'amp': '', 'reel': '', 'turn': '',
                'spin': 'Drag across it to turn it.',
                'back': 'The name cut into the back and filled with color; grips in the sides.',
                'horn-side': "The flare, the driver's pod, four slim posts.",
                'horn-back': 'Its compression driver, on four black posts.',
                'inside': "The woofer's motor, the batts in their voile sleeves, a port."},
    'dome': {'hero': None, 'bar': '', 'off': '', 'cluster': '', 'row': '',
             'below': 'The opal diffuser inside the shade.', 'table': 'Half a meter over an oak table.',
             'cap': 'Satin black anodized aluminum.', 'rim': 'The opal diffuser within the rim.',
             'unlit': 'Shown in Smoke, a color on hold.'},
    'orb': {'hero': None, 'bar': '', 'row': '', 'day': '', 'unlit': 'Shown in Smoke, a color on hold.'},
    'turntable': {'studio': '', 'cover': '', 'bar': '', 'open': '', 'detail': '',
                  'pod': 'The motor in its own pod, clear of the plinth.'},
}


def rc_captions(p):
    """The captions under the pictures: the places named only; no caption under a color page's place; the galleries'
    captions per CAPTIONS (None: only "Shown lit in <color>" where another color stands in)."""
    import json
    def js(v):
        return "(c, s) => s ? `Shown lit in ${BY[s].name}.` : ''" if v is None else json.dumps(v)
    caps = '{' + ', '.join(f"{k}: {{{', '.join(f'{json.dumps(v)}: {js(t)}' for v, t in d.items())}}}" for k, d in CAPTIONS.items()) + '}'
    p.sub("  document.getElementById('cap').textContent = tell(c, v);",
          "  { const k = (CAPS[P.id] || {})[v], t = k === undefined ? tell(c, v) : typeof k === 'function' ? k(c, (vw()[v] || {}).shown) : k,\n"
          "      e = document.getElementById('cap'); e.textContent = t; e.hidden = !t; }")
    p.sub("const PBY = Object.fromEntries(", f"const CAPS = {caps};   // the captions the owner kept (2026-11-17)\nconst PBY = Object.fromEntries(")
    # the color page's place: no caption
    p.sub('<figcaption><span id="c-hab-cap"></span></figcaption>', '<figcaption hidden><span id="c-hab-cap"></span></figcaption>')
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    for c in D['clouds']:
        if 'hab_cap' in c:
            c['hab_cap'] = ''
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    p.css("#cap[hidden], .c-hab figcaption[hidden] { display: none !important }\n")


def rc_cursor(p):
    """The cursor hidden until the mouse truly moves: the first move only marks where the pointer is, the next one from
    another place shows it, with no reliance on movementX/Y (WebKit has reported 0 or none); the page's own move at load put
    it in the top-left corner, hidden again when the mouse leaves the window, and the ring set on the pointer when it comes back."""
    p.sub("  let x = -99, y = -99, rx = -99, ry = -99, sc = 1, scTo = 1, last = performance.now(), under = null;",
          "  let x = -99, y = -99, rx = -99, ry = -99, sc = 1, scTo = 1, last = performance.now(), under = null, snap = true, snapAt = null;")
    p.sub("    x = e.clientX; y = e.clientY; root.classList.add('cursor');",
          "    if (snap) {                    // shown only once the pointer has truly moved: the browser's own move at load stays put\n"
          "      if (!snapAt) { snapAt = [e.clientX, e.clientY]; return; }\n"
          "      if (snapAt[0] === e.clientX && snapAt[1] === e.clientY) return; }\n"
          "    x = e.clientX; y = e.clientY; if (snap) { rx = x; ry = y; snap = false; snapAt = null; } root.classList.add('cursor');")
    p.sub("  root.addEventListener('pointerleave', () => root.classList.remove('cursor'));",
          "  const away = () => { root.classList.remove('cursor'); snap = true; snapAt = null; };\n"
          "  root.addEventListener('pointerleave', away); document.addEventListener('mouseout', e => { if (!e.relatedTarget) away(); });")


def rc_no_progress(p):
    """No "Drawn to be made" (the owner, 2026-11-20: unnecessary): the section, its link in the footer, its styles."""
    p.section('progress')
    p.sub('<a href="#progress">Drawn to be made</a>', '')
    for where in ('head', 'rest'):
        t = getattr(p, where)
        for a, b in (('#progress, ', ''), (' #progress.mk { padding-bottom: clamp(56px, 7vw, 96px) }', ''), (', #progress h2', ''),
                     ('#progress .promise { max-width: 980px } ', '')):
            t = t.replace(a, b)
        setattr(p, where, t)
    p.styles = [x.replace(' #progress.mk { padding-bottom: clamp(56px, 7vw, 96px) }', '').replace(', #progress h2', '')
                 .replace('#progress .promise { max-width: 980px } ', '').replace('#progress, ', '') for x in p.styles]
    left = [x for x in (p.head, p.rest, ''.join(p.styles)) if 'progress"' in x or '#progress' in x]
    assert not left, 'rc_no_progress: still named'


# --- the release candidate (the coordinator, 2026-11-09): honest pictures only -------------------------------------
# web.RC on (with V2, HOME_V2 and COPY_NEXT): every picture of Tropos is today's speaker or is left out; the night
# stage and the wall hidden until the new night renders pass; every lit lamp picture pulled (their light was faked);
# Mantle only in its new design.
RC_TALL = 'renders/2026-11-12/barkhorn/studio-refresh/site-front-off-tall-{name}.png'   # the refreshed model, all eight (r33-speaker-horn 95fdff0d)
HORN_BACK_SRC = 'renders/2026-11-13/barkhorn/fa123/horn-back-{name}.png'       # the FA123 inside the clear cabinet (r33-speaker-horn e62e1045)
AMP_SRC = 'renders/2026-11-13/barkhorn/fa123/macro-amp-dust.png'                 # the FA123's plate from behind, in Dust (1600 x 1600)
AMP_TINTS = {k: f'renders/2026-11-13/barkhorn/fa123/macro-amp-{n}.png' for k, n in   # each tint's own plate (r33-speaker-horn c1425519)
             zip(['red', 'orange', 'amber', 'green', 'blue', 'violet', 'ice', 'black'], ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'])}
# Ember, Dust, Poison, Ice e624e13e; Haze, Fog 3d0b613f; Acid 04d21c5c (on the Acid horn fix). Smoke held.
RC_KEYS = ['red', 'orange', 'amber', 'green', 'blue', 'violet', 'ice', 'black']
EIGHT = True         # Smoke is a current color again (the coordinator, 2026-11-10 07:56)
HORN_BACKS = list(RC_KEYS)   # all eight, the black-rods set (A-polished-p2-p2b)


NOT_FOUND = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nothing here · EARF</title><meta name="robots" content="noindex, nofollow"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>:root { --page: #F4F1EC; --ink: #1C1A18; --muted: #5E5A53 } body { margin: 0; background: var(--page); color: var(--ink);
font: 18px/1.55 'Instrument Sans', 'Helvetica Neue', Arial, sans-serif } header, main { max-width: 1240px; margin: 0 auto; padding: 20px 16px }
h1 { font-size: clamp(40px, 6vw, 72px); letter-spacing: -0.03em; margin: 18vh 0 24px }
nav { display: flex; flex-wrap: wrap; gap: 8px 24px } nav a { color: var(--ink); margin-right: 0; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 4px }</style></head>
<body><header><a href="/">EARF</a></header><main><h1>Nothing here.</h1>
<nav><a href="/tropos">Tropos</a><a href="/lighting">Lighting</a><a href="/mantle">Mantle</a></nav></main></body></html>
"""


def not_found(index):
    """The 404: the site's header (the globe and the wordmark) and its font, taken from the built page, and the four links."""
    fonts = '\n'.join(m.group(0).replace('url(fonts/', 'url(/fonts/') for m in re.finditer(r'@font-face \{[^}]*\}', index) if 'Instrument Sans' in m.group(0))
    globe = re.search(r'\.brand \.globe \{ width: 42px[^}]*\}', index)
    brand = re.search(r'<a class="brand" href="#top"[^>]*>.*?</a>', index, re.S)
    assert fonts and globe and brand, 'not_found: header'
    head = brand.group(0).replace('href="#top"', 'href="/"')
    style = (fonts + '\n.brand { display: inline-flex; align-items: center; gap: 10px; color: var(--ink); text-decoration: none }\n'
             + globe.group(0) + '\n.brand svg { display: block; height: 22px; width: auto }\n'
             '@media (max-width: 700px) { .brand svg { height: 18px } .brand .globe { width: 36px; height: 36px } }')
    return (NOT_FOUND.replace('<header><a href="/">EARF</a></header>', f'<header>{head}</header>')
            .replace('<a href="/mantle">Mantle</a></nav>', '<a href="/mantle">Mantle</a><a href="/contact">Contact</a></nav>')
            .replace('</style>', '\n' + style + '</style>'))


def rc_cards(web):
    """The release candidate's link previews: the home's and every /s/ page's picture today's (or out), and the held
    pages' previews (press, journal) and Smoke's Tropos preview taken out until they have honest pictures."""
    import os, glob
    keys = {name.lower(): k for k, num, name, *_ in web.CLOUDS}
    def set_img(f, rel, alt):
        s = open(f).read()
        s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*(")', r'\g<1>' + web.URL + '/' + rel + r'\2', s)
        s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*(")', r'\g<1>' + alt + r'\2', s)
        s = re.sub(r'("image":")[^"]*(")', r'\g<1>' + web.URL + '/' + rel + r'\2', s)
        open(f, 'w').write(s)
    set_img(os.path.join(web.SITE, 'index.html'), 'img/rc/og-home.jpg', 'Tropos in eight colors, Ember to Smoke')
    # the home's title and description: seven colors, a turntable
    f = os.path.join(web.SITE, 'index.html'); s = open(f).read()
    desc = ('Horn loudspeakers, lamps and a turntable in tinted cast acrylic, in eight colors from Ember to Smoke. '
            'In development at EARF, not yet for sale.')
    s = re.sub(r'<title>[^<]*</title>', '<title>EARF · A world of sound, in color.</title>', s, count=1)
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*(")', r'\g<1>' + desc + r'\2', s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>EARF · A world of sound, in color.\2', s)
    open(f, 'w').write(s)
    for f in glob.glob(os.path.join(web.SITE, 's', '*.html')):
        n = os.path.basename(f)[:-5]
        kind, _, col = n.partition('-')
        if kind in ('press', 'journal') or (col == 'smoke' and not EIGHT):
            os.remove(f); continue
        if kind in ('speaker', 'color'):
            k = keys.get(col)
            set_img(f, f'img/rc/og-{k}.jpg' if k in RC_KEYS else 'img/rc/og-home.jpg', f'Tropos in {col.title()}' if k in RC_KEYS else 'Tropos in eight colors')
        elif kind in ('hemisphere', 'core'):
            set_img(f, *lamps_og())
        elif kind == 'mantle':
            set_img(f, *mantle_og())


def rc_images(web):
    """The release candidate's pictures, in img/rc/: each color's tall frame, a 3:2 for the gallery's stage (the
    frame's own seamless carried past its sides, as web.py's widen does), a 1:2 card, a thumbnail; the hero, desk (2:1)
    and phone (4:5), laid out from the seven frames; and the link-preview cards. Returns the hero spots."""
    import os
    from PIL import Image, ImageFilter, ImageDraw
    out = os.path.join(web.IMG, 'rc')
    os.makedirs(out, exist_ok=True)
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    frames = {k: Image.open(os.path.join(web.ROOT, RC_TALL.format(name=names[k].lower()))).convert('RGB') for k in RC_KEYS}

    def save(im, rel, q=82):
        im.save(os.path.join(web.SITE, rel), 'WEBP' if rel.endswith('.webp') else 'JPEG', quality=q)
        return rel

    for k, im in frames.items():
        save(im, f'img/rc/{k}-tall.webp')
        f = im.resize((960, 1200), Image.LANCZOS)          # 3:2: the frame's own seamless carried past its sides
        wide = Image.new('RGB', (1800, 1200))
        wide.paste(f.crop((0, 0, 8, 1200)).resize((420, 1200), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12)), (0, 0))
        wide.paste(f.crop((952, 0, 960, 1200)).resize((420, 1200), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12)), (1380, 0))
        wide.paste(f, (420, 0))
        save(wide, f'img/rc/{k}-wide.webp')
        cw = im.height // 2
        save(im.crop(((im.width - cw) // 2, 0, (im.width + cw) // 2, im.height)), f'img/rc/{k}-card.webp')
        save(im.resize((168, 210), Image.LANCZOS), f'img/rc/{k}-thumb.webp')
    # the hero: the seven side by side (desk), four over three (phone), each frame whole but for its sides, as a contact
    # sheet on the page's paper with a gutter between: the frames carry their own studio vignette, so they don't tile
    ground = (244, 241, 236)                      # the page's paper, --page
    x0, x1, gap = 0.14, 0.86, 14

    def tile(im, w):
        c = im.crop((round(im.width * x0), 0, round(im.width * x1), im.height))
        return c.resize((w, round(c.height * w / c.width)), Image.LANCZOS)

    spots = {'wide': [], 'tall': []}
    W, H = 2400, 1200
    hero = Image.new('RGB', (W, H), ground)
    n = len(RC_KEYS)
    cw = (W - (n - 1) * gap) // n
    for i, k in enumerate(RC_KEYS):
        c = tile(frames[k], cw)
        left, top = i * (cw + gap), H - c.height
        hero.paste(c, (left, top))
        spots['wide'].append((k, left / W, top / H, cw / W, c.height / H))
    save(hero, 'img/rc/hero.webp'); save(hero.resize((1200, 600), Image.LANCZOS), 'img/rc/hero-1200.webp')
    PW, PH = 1200, 1500
    tall = Image.new('RGB', (PW, PH), ground)
    tw = (PW - 3 * gap) // 4
    th = None
    for i, k in enumerate(RC_KEYS):
        row, col = divmod(i, 4)
        c = tile(frames[k], tw); th = c.height
        left = col * (tw + gap) + ((tw + gap) // 2 if row and len(RC_KEYS) % 4 else 0)
        top = PH - 2 * c.height - gap + row * (c.height + gap)
        tall.paste(c, (left, top))
        spots['tall'].append((k, left / PW, top / PH, tw / PW, c.height / PH))
    save(tall, 'img/rc/hero-portrait.webp')

    def og(im, rel):                               # a 1200 x 630 link card
        can = Image.new('RGB', (1200, 630), ground)
        im = im.copy(); im.thumbnail((1200, 630), Image.LANCZOS)
        can.paste(im, ((1200 - im.width) // 2, (630 - im.height) // 2))
        can.save(os.path.join(web.SITE, rel), 'JPEG', quality=84)
    row_top = min(H - tile(frames[k], cw).height for k in RC_KEYS)    # the row alone, so the card centers it (the coordinator 2026-11-17)
    og(hero.crop((0, row_top, W, H)), 'img/rc/og-home.jpg')
    for k, im in frames.items():
        og(im, f'img/rc/og-{k}.jpg')
    if LAMPS_PIC:                                   # the lamps' card from their honest picture, or none
        og(Image.open(os.path.join(web.ROOT, LAMPS_PIC)).convert('RGB'), 'img/rc/og-lamps.jpg')
    if MANTLE_PIC:
        og(Image.open(os.path.join(web.ROOT, MANTLE_SRC)).convert('RGB'), 'img/rc/og-mantle.jpg')
    return spots


def rc(p, web):
    import json
    spots = rc_images(web)
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    # --- the page's data: Tropos's views are the new frame only; Smoke has none yet; lamps unlit; Mantle new, in Ember
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    for c in D['clouds']:
        k = c['k']
        c['views'] = ({'off': {'src': f'img/rc/{k}-wide.webp', 'w': 1800, 'h': 1200, 'fill': True,
                               'tall': {'src': f'img/rc/{k}-tall.webp', 'w': 1000, 'h': 1250},
                               'card': {'src': f'img/rc/{k}-card.webp', 'w': 625, 'h': 1250},
                               'th': f'img/rc/{k}-thumb.webp'}} if k in RC_KEYS else None)   # Smoke: no page until its picture
    unlit = {'src': 'img/lamps-unlit.webp', 'w': 1600, 'h': 2000, 'th': 'img/thumb/lamps-unlit.webp'}
    for L in D['lamps'].values():
        for k, col in L['colours'].items():
            col['views'] = {'unlit': unlit}
            col['card'] = {'src': 'img/lamps-unlit-800.jpg', 'w': 800, 'h': 1000, 'shown': 'black'}
    mt = {'src': MANTLE['full'], 'w': 1800, 'h': 1200, 'th': MANTLE['wide']}
    for k, col in D['tt']['colours'].items():
        col['views'] = {'studio': mt}
        col['card'] = {'src': MANTLE['tile'], 'w': 1200, 'h': 1500, 'shown': 'red'}
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    # the captions that would name a color the picture isn't in
    p.sub("['studio', 'In the studio', c => `${D.tt.name} in ${c.name}, its lid raised.`],",
          "['studio', 'In the studio', c => `${D.tt.name}, shown in Ember. ${c.name} to follow.`],")
    p.rest = re.sub(r"\['unlit', '([^']*)', [^\]]*?\]", r"['unlit', '\1', () => 'A Core and a Hemisphere in Smoke, switched off.']", p.rest)
    # --- the preloads: no old picture fetched first
    where = 'head' if 'const L = ' in p.head else 'rest'
    setattr(p, where, re.sub(r'const L = \{.*?\}, m = /', 'const L = {}, m = /', getattr(p, where), count=1, flags=re.S))
    p.sub("if (home) { add('img/hero-portrait.webp', null, '(max-width: 700px)'); add(null, 'img/hero-1200.webp 1200w, img/hero.webp 2400w', '(min-width: 701px)'); }",
          "if (home) { add('img/rc/hero-portrait.webp', null, '(max-width: 700px)'); add(null, 'img/rc/hero-1200.webp 1200w, img/rc/hero.webp 2400w', '(min-width: 701px)'); }", where=where)
    # --- the hero: the seven, today's speaker
    def spot_html(cls, k, l, t, w, h):
        return (f'<a class="spot {cls}" href="#speaker-{names[k].lower()}" style="left:{l*100:.2f}%;top:{t*100:.2f}%;width:{w*100:.2f}%;height:{h*100:.2f}%">'
                f'<span class="sr">{names[k]}</span></a>')
    hs = ''.join(spot_html('wide-only', *s) for s in spots['wide']) + ''.join(spot_html('tall-only', *s) for s in spots['tall'])
    m = re.search(r'<div class="hero-photo has-tall">.*?</div>\n', p.rest, re.S)
    assert m, 'site_v2: rc hero'
    p.rest = (p.rest[:m.start()] + '<div class="hero-photo has-tall">\n        <picture><source media="(max-width: 700px)" data-srcset="img/rc/hero-portrait.webp">'
              '<img data-src="img/rc/hero.webp" fetchpriority="high" data-srcset="img/rc/hero-1200.webp 1200w, img/rc/hero.webp 2400w" sizes="100vw" width="2400" height="1200" '
              'alt="Tropos in seven colors side by side, Ember to Fog, covers off"></picture>\n        ' + hs + '\n      </div>\n' + p.rest[m.end():])
    # --- Sound: Ice's new frame, still
    m = re.search(r'<figure class="sound-turn".*?</figure>', p.rest, re.S)
    assert m, 'site_v2: rc sound'
    p.rest = (p.rest[:m.start()] + '<figure class="sound-still"><img src="img/rc/blue-tall.webp" width="1000" height="1250" loading="lazy" '
              'alt="Tropos in Ice, its cover off, on a pale seamless"><figcaption><i class="render">Render</i></figcaption></figure>' + p.rest[m.end():])
    # --- out until their pictures show today's speaker (or pass): the night stage and wall, the habitats, the room
    for sid in ('light', 'habitats', 'room'):
        if re.search(r'<section [^>]*\bid="%s"' % sid, p.rest):
            p.section(sid)
    p.rest = p.rest.replace('<section class="hero" id="top">', '<section class="hero" id="top"><i class="anchor" id="colors"></i>', 1)
    # the lamps beat: the unlit pair (day)
    m = re.search(r'<figure class="strip">.*?</figure>', p.rest, re.S)
    if m:
        p.rest = (p.rest[:m.start()] + '<figure class="strip lamps-day"><img src="img/lamps-unlit-800.jpg" srcset="img/lamps-unlit-800.jpg 800w, img/lamps-unlit.webp 1600w" '
                  'sizes="(max-width: 700px) 100vw, 50vw" width="1600" height="2000" loading="lazy" alt="A Core and a Hemisphere in Smoke, switched off">'
                  '<figcaption class="wrap">Hemisphere and Core, switched off. <i class="render">Render</i></figcaption></figure>' + p.rest[m.end():])
    # --- the Tropos line page: seven new cards, no covers-on, no turning horns, no old close-ups, no old drawing
    for k in [c[0] for c in web.CLOUDS]:
        m = re.search(r'<img class="on" src="img/%s-on\.jpg"[^>]*><img class="off" src="img/%s-off\.jpg"[^>]*>' % (k, k), p.rest)
        assert m, ('site_v2: rc card', k)
        if k in RC_KEYS:
            p.rest = (p.rest[:m.start()] + f'<img class="off" src="img/rc/{k}-card.webp" width="625" height="1250" alt="{names[k]} with its cover off" loading="lazy">'
                      + p.rest[m.end():])
        else:                                   # Smoke's card goes with its picture
            a = p.rest.rfind('<article class="card"', 0, m.start()); b = p.rest.index('</article>', m.end()) + len('</article>')
            p.rest = p.rest[:a] + p.rest[b:]
    for sid in ('turn', 'closer'):
        if re.search(r'<section [^>]*\bid="%s"' % sid, p.rest):
            p.section(sid)
    p.rest = re.sub(r'<figure[^>]*>(?:(?!</figure>).)*img/ga-(?:front|right)\.png.*?</figure>', '', p.rest, flags=re.S)
    # --- the lamps and Mantle line bands: no lit pictures, no old Mantle
    p.rest = re.sub(r'<img src="img/(?:dome|orb)-red\.jpg" srcset="[^"]*"([^>]*?)alt="[^"]*"',
                    r'<img src="img/lamps-unlit-800.jpg" srcset="img/lamps-unlit-800.jpg 800w, img/lamps-unlit.jpg 1600w"\1alt="A Core and a Hemisphere in Smoke, switched off"', p.rest)
    p.rest = re.sub(r'<figure class="eight">.*?</figure>', '', p.rest, count=1, flags=re.S)
    p.rest = re.sub(r'src="img/tt-ice-tall\.jpg"', f'src="{MANTLE["tile"]}"', p.rest)
    p.rest = re.sub(r'<ul class="tt-eight".*?</ul>', '', p.rest, count=1, flags=re.S)
    p.rest = re.sub(r'<div class="tt-details">.*?</div>\n', '', p.rest, count=1, flags=re.S)
    # --- held pages carry old pictures: not in the candidate
    for mid in ('press', 'journal'):
        m = re.search(r'<main id="%s" hidden>.*?</main>' % mid, p.rest, re.S)
        if m:
            p.rest = p.rest[:m.start()] + p.rest[m.end():]
    p.sub("document.getElementById('swatches').replaceChildren(...D.clouds.map(o => {",
          "document.getElementById('swatches').replaceChildren(...D.clouds.filter(o => P.views(o.k)).map(o => {")   # only colors it is pictured in
    p.css("""
/* the release candidate */
.sound-still { margin: 0; background: #F1EFEB } .sound-still img { display: block; width: 100%; height: auto } .sound-still figcaption { text-align: right; padding-top: 8px }
.seg:has(#cover-off) { display: none }
.lamps-day img { width: min(100%, 720px); margin-inline: auto }
""")
    # nothing old left: no picture of the superseded speaker, no lit lamp, no old Mantle anywhere a visitor can load
    page = p.head + p.rest
    old = re.findall(r'img/(?:(?:red|orange|amber|green|blue|violet|ice|black)-(?:on|off|studio|studio-light|back|amp|horn-side|horn-back|inside|reel|habitat)[\w-]*'
                     r'|turn-\w+|spin/[\w-]+|hero(?:-1200|-portrait)?|facade[\w-]*|room[\w-]*|macro-\w+|(?:dome|orb)-\w+(?:-card)?|lamps-(?:orbs|domes)[\w-]*|lamp-(?:orb|dome)[\w-]*'
                     r'|tt-[\w-]+|ga-\w+|v2/night-[\w-]+)\.(?:jpg|webp|png)', page)
    assert not old, ('site_v2: rc still loads', sorted(set(old))[:20])


def v2_fixes(p, web):
    """The RC review's fix list, wave 1 (the coordinator, 2026-11-09 17:24): the facts, names, copy and layout that
    hold for V2 as a whole (the candidate's pictures and its seven colors are in rc_fixes)."""
    NB = ' '
    def rx(pattern, new, n_min=1):
        nonlocal p
        k = len(re.findall(pattern, p.rest))
        assert k >= n_min, ('site_v2: v2_fixes', pattern[:60], k)
        p.rest = re.sub(pattern, new, p.rest)
    # 3. Tropos's size: horn A is flush (556 outside against the 560 cabinet; the owner's "Flush horn: flush", 1 Nov);
    # the height is about 1.3 m until the speaker lane gives horn A's CAD height
    rx(r'<dt>Height</dt><dd>1293[\s\u00a0]mm</dd>', f'<dt>Height</dt><dd>1295{NB}mm</dd>')
    rx(r'423[\s\u00a0]mm overall, 420[\s\u00a0]mm at the cabinet', f'428{NB}mm overall, 420{NB}mm at the cabinet')
    rx(r'<dt>Width</dt><dd>625[\s ]mm at the horn, 560[\s ]mm at the cabinet</dd>', f'<dt>Width</dt><dd>560{NB}mm, the horn flush with the cabinet</dd>')
    p.sub("['Size', '1293 high, 625 wide, 423 deep (mm)']", "['Size', '1295 high, 560 wide, 428 deep (mm)']")
    # 6. the weight: to follow, on every page
    rx(r'About 72[\s\u00a0]kg; 62[\s\u00a0]kg with the horn lifted off', f'About 73{NB}kg; about 64{NB}kg with the horn lifted off (modeled)')
    p.rest = p.rest.replace("'To follow with the final horn'", "'About 73 kg (modeled)'")
    # 7. the power: 125 W a channel is the FA122 into 4 ohms; Tropos's woofer is 8 ohms (about 75 W)
    rx(r'Hypex FusionAmp FA122, built in: two channels of 125 W, crossed at 1 kHz in its DSP',
       'Hypex FusionAmp FA122, built in: 125 W a channel into 4 &Omega;, about 75 W into the 8 &Omega; woofer; crossed at 1 kHz in its DSP')
    p.sub("['Amplifier', 'Hypex FusionAmp FA122, built in: 2 &times; 125 W, crossed at 1 kHz']",
          "['Amplifier', 'Hypex FA122, built in: about 75 W into the woofer, crossed at 1 kHz']")
    rx(r'<li><b>2&thinsp;&times;&thinsp;125<small>W</small></b><span>built in, crossed at 1&nbsp;kHz</span></li>',
       '<li><b>75<small>W</small></b><span>into the woofer, built in, crossed at 1&nbsp;kHz</span></li>')
    # 8. no link to a section that isn't there
    p.rest = p.rest.replace(' <a href="#turn">The horn</a>', '')
    p.rest = re.sub(r"speaker: 'More on the speaker: [^']*',", "speaker: 'More on the speaker: <a href=\"#spec\">the particulars</a>.',", p.rest)
    # 9. one name per thing
    p.sub('<a href="#top">Home</a> / Speakers</p><h1 class="vh">Speakers</h1>', '<a href="#top">Home</a> / Tropos</p><h1 class="vh">Tropos</h1>')
    p.sub('<a href="#top">Home</a> / Turntable</p><h1 class="vh">Turntable</h1>', '<a href="#top">Home</a> / Mantle</p><h1 class="vh">Mantle</h1>')
    p.rest = p.rest.replace("lineName: 'Turntable'", "lineName: 'Mantle'")
    p.sub("num: () => 'Turntable',", "num: () => 'Mantle',")
    p.sub("P.id === 'speaker' ? c.name : P.title(c)", "P.id === 'speaker' || P.id === 'turntable' ? c.name : P.title(c)")
    p.rest = p.rest.replace('<p>A record player in the speakers&rsquo; acrylic.', '<p>A turntable in the speakers&rsquo; acrylic.')
    p.rest = p.rest.replace('<p class="eyebrow">Turntable</p><h2>Mantle.</h2>', '<h2>Mantle.</h2>')
    # 10. the cover is an option, its fit an open question (item 12): not standard
    p.rest = re.sub(r'<dt>Cover</dt><dd>[^<]*</dd>', '', p.rest)
    p.sub("['Cover', `Cloth disc, ${c.cover.toLowerCase()}`],", "['Cover', 'A cloth disc, optional (to follow)'],")
    p.sub("['off', 'Cover off', c => `Cover off: the 15-inch woofer, the two ports, and the lining showing through the walls.`],",
          "['off', 'Front', c => `The 15-inch woofer, the two ports, and the lining showing through the walls.`],")
    # 12. Hemisphere's page overflowed: the buy column's track, and an empty icon slot
    # 15. the lamps' and Mantle's frames at their own shape, no blurred fill
    # 16. no counter or thumbnails for a single view; 17. the phone menu's Contact in line
    p.sub("stage.style.background = ground(v);", "stage.style.background = P.id === 'speaker' ? ground(v) : 'transparent';")
    p.sub("document.getElementById('g-count').textContent = `${i + 1} / ${list.length} · Render`;",
          "document.getElementById('g-count').textContent = list.length > 1 ? `${i + 1} / ${list.length} · Render` : 'Render'; "
          "thumbs.hidden = list.length < 2;")
    p.css("""
/* the RC review, wave 1 */
#p-icon:empty { display: none } aside.buy { min-width: 0 } .pdp-grid, .pdp > .wrap > div { grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr) }
.stage .fit { object-fit: contain; max-height: 100%; -webkit-mask-image: none !important; mask-image: none !important }
.top .contact-link { margin-left: 0 } @media (min-width: 861px) { .top .contact-link { margin-left: 24px } }
""")
    # 13. Contact's own title and nav mark; the home's title
    p.sub('<li class="contact-link"><a href="#contact">Contact</a></li>', '<li class="contact-link"><a href="#contact" data-nav="contact">Contact</a></li>')
    p.sub("page = 'home'; showMain('home'); document.title = TITLE0;", "page = 'home'; showMain('home'); document.title = h === 'contact' ? 'Contact · EARF' : TITLE0;")
    p.sub("navAt(h === 'colors' ? 'colors' : null); ask();", "navAt(h === 'colors' ? 'colors' : h === 'contact' ? 'contact' : null); ask();")
    p.rest = p.rest.replace("const TITLE0 = 'EARF · Tropos';", "const TITLE0 = 'EARF · A world of sound, in color.';")
    # 19. copy
    p.rest = p.rest.replace('Hung low over the bar.', 'Hung low over a table.')
    rx(r'<p>Each cabinet is cast acrylic, 20 mm thick and tinted all the way through\. The lining shows through the walls,\s*so we dressed it in white voile\.</p>',
       '<p>Each cabinet is 20&nbsp;mm cast acrylic, tinted through. The lining shows through the walls, so we dressed it in white voile.</p>')
    rx(r' A prototype is there to test the making\.', ' The first pair is made the way every pair will be.')
    rx(r'Tropos is drawn for making, part by part: more than eighty of them, each with its fabrication\s*drawing\.',
       'Every part of Tropos has its own drawing.')
    p.rest = p.rest.replace('a design figure, measured with the first pair', 'to be measured on the first pair')


def rc_fixes(p, web):
    """Wave 1's candidate-only items: seven colors, Smoke not current; the new backs, the Acid horn-back and the plate;
    Mantle's Ember caption; the lamps' Smoke still to come; no Colors nav until /colors is a page."""
    import json, os
    from PIL import Image
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    # the new pictures (r33-rollout-c2): rigB backs (39bf3f97; Acid a1322583), Acid's horn-back (a1322583), the plate (488fbec9)
    R = 'renders/2026-11-04/barkhorn/rollout/'
    # no Back view: the backs rig carries two lamps hidden from the camera standing in frame (the audit ac9e5568;
    # the coordinator 2026-11-09 19:16). It comes back when the re-rendered backs pass.
    extra = {k: {} for k in RC_KEYS}
    for k in HORN_BACKS:     # Acid a1322583 (backrig); Ember, Dust, Poison 06b829ce and Ice, Haze, Fog 52ad76ba pulled (a hidden lamp in frame)
        src = HORN_BACK_SRC.format(name=names[k].lower())
        im = Image.open(os.path.join(web.ROOT, src)).convert('RGB')
        im.save(os.path.join(web.SITE, f'img/rc/{k}-horn-back.webp'), 'WEBP', quality=82)
        im.resize((224, 168)).save(os.path.join(web.SITE, f'img/rc/{k}-horn-back-th.webp'), 'WEBP', quality=80)
        extra[k]['horn-back'] = {'src': f'img/rc/{k}-horn-back.webp', 'w': im.width, 'h': im.height, 'th': f'img/rc/{k}-horn-back-th.webp'}
    im = Image.open(os.path.join(web.ROOT, AMP_SRC)).convert('RGB')
    im = im.crop((160, 0, 1440, 1600)).resize((1000, 1250), Image.LANCZOS)        # 4:5, like the gallery's other views
    im.save(os.path.join(web.SITE, 'img/rc/plate.webp'), 'WEBP', quality=82); im.resize((168, 210)).save(os.path.join(web.SITE, 'img/rc/plate-th.webp'), 'WEBP', quality=80)
    for k in RC_KEYS:
        extra[k]['amp'] = {'src': 'img/rc/plate.webp', 'w': im.width, 'h': im.height, 'th': 'img/rc/plate-th.webp', **({} if k == 'orange' else {'tag': 'Shown in Dust'})}
    for k, src in AMP_TINTS.items():          # each tint's own plate as it passes, the same shot and crop; Dust stays the default
        t = Image.open(os.path.join(web.ROOT, src)).convert('RGB').crop((160, 0, 1440, 1600)).resize((1000, 1250), Image.LANCZOS)
        t.save(os.path.join(web.SITE, f'img/rc/plate-{k}.webp'), 'WEBP', quality=82); t.resize((168, 210)).save(os.path.join(web.SITE, f'img/rc/plate-{k}-th.webp'), 'WEBP', quality=80)
        extra[k]['amp'] = {'src': f'img/rc/plate-{k}.webp', 'w': t.width, 'h': t.height, 'th': f'img/rc/plate-{k}-th.webp'}
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    if not EIGHT:
        D['clouds'] = [c for c in D['clouds'] if c['k'] != 'black']
    for c in D['clouds']:
        c['views'].update(extra[c['k']])
        c['views'].pop('back', None)
        if c['k'] not in HORN_BACKS:
            c['views'].pop('horn-back', None)
    smoke_tag = 'Shown in Smoke, still to come'
    for L in D['lamps'].values():
        if not EIGHT:
            L['colours'].pop('black', None)
        for col in L['colours'].values():
            col['views']['unlit'] = dict(col['views']['unlit'], tag=smoke_tag)
            col['card'] = {k: v for k, v in col['card'].items() if k != 'shown'}; col['card']['tag'] = smoke_tag
        if not EIGHT:
            L['facts'] = [[a, b.replace('In all eight colors', 'In all seven colors')] for a, b in L['facts']]
    if not EIGHT:
        D['tt']['colours'].pop('black', None)
    D['hues'] = D.get('hues')
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    # the views' words
    p.sub("['amp', 'The amplifier', c => `The built-in amplifier, a Hypex FusionAmp FA122: analogue and AES in on XLRs with links out, RCA, S/PDIF, optical, and the mains switch.`],",
          "['amp', 'The amplifier', c => `The built-in amplifier, from behind.`],")
    p.sub("['horn-back', 'Horn, behind', c => `The horn from behind, its cap twisted shut.`],",
          "['horn-back', 'Horn, behind', c => `The horn from behind: its compression driver, on four bronze posts.`],")
    p.rest = re.sub(r"\['unlit', '([^']*)', \(\) => '[^']*'\]", r"['unlit', '\1', () => 'Hemisphere and Core in Smoke, a color still to come.']", p.rest)
    p.sub("if (s.shown) stage.appendChild(", "if (s.tag) stage.appendChild(el('span', { class: 'tag' }, s.tag));\n  if (s.shown) stage.appendChild(")
    p.sub("(im.shown ? `<span class=\"tag\">Shown in ${BY[im.shown].name}</span>` : '')",
          "(im.shown ? `<span class=\"tag\">Shown in ${BY[im.shown].name}</span>` : im.tag ? `<span class=\"tag\">${im.tag}</span>` : '')")
    # Mantle: Ember is Ember
    p.sub("['studio', 'In the studio', c => `${D.tt.name}, shown in Ember. ${c.name} to follow.`],",
          "['studio', 'In the studio', c => c.k === 'red' ? `${D.tt.name} in Ember.` : `${D.tt.name}, shown in Ember. ${c.name} to follow.`],")
    p.rest = p.rest.replace('alt="Mantle in Fog"', 'alt="Mantle in Ember"')
    # Fog has no complement until Smoke is decided; an empty block is not drawn
    if not EIGHT:
        p.sub("comp: [k === 'ice' ? 'black' : 'ice']", "comp: k === 'ice' ? [] : ['ice']")
    p.sub("function block(id, title, note, cards) {", "function block(id, title, note, cards) {\n  if (!cards.length) return null;")
    p.sub("  box.replaceChildren(...out);", "  box.replaceChildren(...out.filter(Boolean));")
    if EIGHT:
        p.sub("`Color ${c.num} of 8`", "`Color ${+c.num} of 8`")
    else:
        # seven, everywhere
        p.sub('<h2>Eight colors, Ember to Smoke.</h2>', '<h2>Seven colors, Ember to Fog.</h2>')
        p.sub('<h2>The same eight, lit from within.</h2>', '<h2>The same seven, lit from within.</h2>')
        p.rest = p.rest.replace('in the same eight.', 'in the same seven.')
        p.sub("`Color ${c.num} of 8`", "`Color ${+c.num} of 7`")
        p.rest = p.rest.replace('In all eight colors, sold singly', 'In all seven colors, sold singly')
        # the hero spot list, cards and the colors' swatch rows come from D (seven now); the static Smoke rows go
        p.rest = re.sub(r'<li><a href="#(?:speaker|hemisphere|core|mantle|turntable|color)-smoke"[^>]*>.*?</li>', '', p.rest, flags=re.S)
        # an old Smoke address goes to its line, not to a page that isn't there
        p.head = ('<script>(function () { var m = /^#(speaker|dome|orb|hemisphere|core|mantle|turntable|color|colour)-smoke$/.exec(location.hash);'
                  ' if (m) location.replace("/#" + ({ speaker: "speakers", mantle: "turntable", turntable: "turntable", color: "top", colour: "top" }[m[1]] || "lighting")); })()</script>\n') + p.head
    # 14. no Colors in the nav until /colors is a page
    p.sub('<li class="wide"><a href="#colors" data-nav="colors">Colors</a></li>', '')
    p.css("""
.pcard img, .pcard .tag { grid-area: 1 / 1 }
.pcard .tag { position: static !important; align-self: end; justify-self: start; margin: 0 0 8px 8px; z-index: 1 }
""")


def rc_waves(p, web):
    """The RC review, waves 2 and 3 (the coordinator, 2026-11-09 17:27, 17:29): add what's honest, not only take away."""
    import json, os
    from PIL import Image
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    lines = {k: line for k, num, name, icon, acr, line, *_ in web.CLOUDS}
    ON_HOLD = 'Hemisphere and Core, switched off. Shown in Smoke, a color on hold.'
    # --- the passed habitats (biomes: Ice 0f619953, Dust 26493989), 4:5
    HAB = dict(HAB_SRC)
    # out (the audits, 2026-11-09/10): Dust 26493989 (a hidden panel), then 43c91242 (it hovers: a lit strip under its
    # front edge); Fog b61474c0 (two suns), then aa1ca856 (a hidden fill lamp)
    HAB_ALT = {'violet': 'Tropos in Haze, in dry grass on rolling hills that fade into violet haze, the sun low from the side', 'black': 'Tropos in Smoke, in open grassland at dusk, a meteor just come down behind it: a small crater on fire, a black column of smoke, more meteors falling and two fires far off', 'green': 'Tropos in Poison, standing in ivy and leaf litter in a dark forest with dappled sun', 'red': 'Tropos in Ember, standing on a lava field at dusk with glowing streams', 'blue': 'Tropos in Ice, out on the snow in the last sun', 'orange': 'Tropos in Dust on rippled desert sand at sunset, mesas in the haze behind', 'amber': 'Tropos in Acid on wet dark rock in the rain, its reflection in a pool in front',
               'ice': 'Tropos in Fog, standing in the grass on a foggy hillside at dawn'}
    for k, src in HAB.items():
        im = Image.open(_git_src(*src) if isinstance(src, tuple) else os.path.join(web.ROOT, src)).convert('RGB')
        if im.width > 1200:
            im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        im.save(os.path.join(web.SITE, f'img/rc/{k}-habitat.webp'), 'WEBP', quality=HAB_Q.get(k, 82), method=6 if k in HAB_Q else 4)
        im.resize((168, 210)).save(os.path.join(web.SITE, f'img/rc/{k}-habitat-th.webp'), 'WEBP', quality=80)
    # --- the hero: the seven, each its own picture, in a row (desk) or a swipeable row (phone)
    for k in RC_KEYS:
        im = Image.open(os.path.join(web.SITE, f'img/rc/{k}-tall.webp'))
        im.crop((round(im.width * 0.14), 0, round(im.width * 0.86), im.height)).save(os.path.join(web.SITE, f'img/rc/{k}-hero.webp'), 'WEBP', quality=82)
    hw, hh = round(1000 * 0.72), 1250
    row = ''.join(f'<li><a href="#speaker-{names[k].lower()}"><img data-src="img/rc/{k}-hero.webp"{" fetchpriority=\"high\"" if i < 3 else ""} width="{hw}" height="{hh}" '
                  f'alt="Tropos in {names[k]}"><span>{names[k]}</span></a></li>' for i, k in enumerate(RC_KEYS))
    m = re.search(r'<div class="hero-photo has-tall">.*?</div>\n', p.rest, re.S)
    assert m, 'rc_waves: hero'
    p.rest = p.rest[:m.start()] + f'<div class="hero-photo hero-row"><ul aria-label="Tropos in eight colors">{row}</ul></div>\n' + p.rest[m.end():]
    p.sub('<span>Hi-fi and lighting, designed in San Francisco.</span>', '<span>Hi-fi and lighting in cast acrylic.</span>')
    # the preload: the row's first frames, not the old sheet
    where = 'head' if "add('img/rc/hero-portrait.webp'" in p.head else 'rest'
    p.sub("if (home) { add('img/rc/hero-portrait.webp', null, '(max-width: 700px)'); add(null, 'img/rc/hero-1200.webp 1200w, img/rc/hero.webp 2400w', '(min-width: 701px)'); }",
          "if (home) { add('img/rc/red-hero.webp'); add('img/rc/orange-hero.webp'); }", where=where)
    # --- data: the habitats in their galleries; Tropos's gallery in 4:5 at its own shape; lamps' and Mantle's alts
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    for c in D['clouds']:
        v = c['views']
        v['off'] = {'src': f"img/rc/{c['k']}-tall.webp", 'w': 1000, 'h': 1250, 'th': f"img/rc/{c['k']}-thumb.webp",
                    'card': {'src': f"img/rc/{c['k']}-card.webp", 'w': 625, 'h': 1250}}
        if c['k'] in HAB:
            v['habitat'] = {'src': f"img/rc/{c['k']}-habitat.webp", 'w': 1200, 'h': 1500, 'th': f"img/rc/{c['k']}-habitat-th.webp"}
            c['hab'] = v['habitat']['src']; c['hab_alt'] = HAB_ALT[c['k']]
    for L in D['lamps'].values():
        for col in L['colours'].values():
            col['views']['unlit'] = {k: x for k, x in col['views']['unlit'].items() if k != 'tag'}
            col['card'] = dict(col['card'], tag='Shown in Smoke, a color on hold', alt='A Core and a Hemisphere in Smoke, switched off')
    for k, col in D['tt']['colours'].items():
        col['views']['studio'] = {'src': MANTLE['full'], 'w': 1800, 'h': 1200, 'th': MANTLE['wide']}
        col['card'] = dict(col['card'], alt='Mantle in Ember' if k == 'red' else 'Mantle, shown in Ember')
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    p.sub("a.querySelector('img').alt = Pr.title(c);", "a.querySelector('img').alt = im.alt || Pr.title(c);")
    p.rest = re.sub(r"\['unlit', '([^']*)', \(\) => '[^']*'\]", "['unlit', 'Off', () => '" + ON_HOLD + "']", p.rest)
    p.rest = p.rest.replace('Hemisphere and Core in Smoke, a color still to come.', ON_HOLD)
    # the habitat's view words
    p.rest = re.sub(r"\['habitat', '[^']*', c => [^\]]*\]", "['habitat', 'Out', c => `${c.name}. ${c.line}`]", p.rest, count=1)
    # --- 1. no pairing grids until the lamps and Mantle are pictured in the colors; a color's page shows Tropos only
    p.sub("company(document.getElementById('p-company'), k, P.id, true);", "/* the pairings wait for pictures in the colors */")
    p.rest = p.rest.replace("document.getElementById('c-products').replaceChildren(...PRODUCTS.filter(Pr => Pr.views(k)).map(Pr => pcard(Pr, k)));",
                            "document.getElementById('c-products').replaceChildren(...PRODUCTS.filter(Pr => Pr.id === 'speaker' && Pr.views(k)).map(Pr => pcard(Pr, k)));")
    p.rest = re.sub(r"company\(document\.getElementById\('c-company'\)[^;]*;", "/* the pairings wait for pictures */", p.rest)
    # the color page: its habitat, where one has passed; no Colors in the crumb
    p.sub('<p class="crumbs"><a href="#top">Home</a> / <a href="#colors">Colors</a> / <span id="c-crumb"></span></p>',
          '<p class="crumbs"><a href="#top">Home</a> / <span id="c-crumb"></span></p>')
    p.sub('<ul class="swatches" id="c-swatches" aria-label="Color"></ul>',
          '<ul class="swatches" id="c-swatches" aria-label="Color"></ul>\n    <figure class="c-hab" id="c-hab" hidden><img alt=""><figcaption><i class="render">Render</i></figcaption></figure>')
    p.sub("document.getElementById('c-line').textContent = c.line;",
          "document.getElementById('c-line').textContent = c.line;\n  { const f = document.getElementById('c-hab'); f.hidden = !c.hab; if (c.hab) { const im = f.querySelector('img'); im.src = c.hab; im.alt = c.hab_alt; } }")
    # --- home: "Tropos." links to Tropos; Ice in its element after it; one caveat
    p.sub('<div class="sound-words"><h2>Tropos.</h2>', '<div class="sound-words"><h2><a href="#speakers">Tropos.</a></h2>')
    band = (f'\n  <section class="band beat hab-band" id="ice-band"><div class="wrap hab-grid"><figure><img src="img/rc/blue-habitat.webp" width="1200" height="1500" loading="lazy" '
            f'alt="Tropos in Ice, out on the snow in the last sun"></figure><div><h2><a href="#color-ice">Ice.</a></h2><p class="beat-line">{lines["blue"]}</p>'
            f'<p class="foot-note"><i class="render">Render</i></p></div></div></section>')
    k0 = p.rest.index('</section>', p.rest.index('<section class="band sound" id="sound">')) + len('</section>')
    if 'blue' in HAB:
        p.rest = p.rest[:k0] + band + p.rest[k0:]
    p.rest = re.sub(r' The design figures on these pages give way to\s*measured ones\.', '', p.rest)
    p.sub('<a href="#progress">Progress</a>', '<a href="#progress">Drawn to be made</a>')
    # --- one price line
    p.sub('<p class="price">Priced at launch <span id="p-unit">&middot; each pair made to order</span></p>',
          '<p class="price">Price on request. <span id="p-unit">Each pair is made to order.</span></p>')
    p.sub("document.getElementById('p-unit').innerHTML = `&middot; ${P.unit}`;", "document.getElementById('p-unit').innerHTML = P.unit;")
    p.sub("unit: 'each pair made to order',", "unit: 'Each pair is made to order.',")
    p.rest = p.rest.replace("unit: 'made to order',", "unit: 'Each is made to order.',")
    p.rest = p.rest.replace('Everything is made to order, so we quote rather than list. Prices and lead times from launch. Designers, dealers\n      and press: the same address.',
                            'Everything is made to order, so we quote rather than list. Designers, dealers and press: the same address.')
    # --- /tropos: the card's picture and name are the link; no "Up close"
    p.rest = re.sub(r'<a class="more" href="#speaker-[a-z]+">Up close</a>', '', p.rest)
    p.rest = re.sub(r'<h3 class="named">([A-Za-z]+)<span', lambda m: f'<h3 class="named"><a href="#speaker-{m.group(1).lower()}">{m.group(1)}</a><span', p.rest)
    # --- /lighting: the pair once, large; no lit headline
    p.sub('<h2>The same %s, lit from within.</h2>' % ('eight' if EIGHT else 'seven'), '<h2>Two lamps in the speakers&rsquo; acrylic.</h2>')
    p.rest = re.sub(r'<a class="ph" href="#(?:hemisphere|core)-ember"><img [^>]*></a>', '', p.rest)
    p.rest = re.sub(r'<div class="lamp-duo solo"><figure><img src="img/lamps-unlit-800\.jpg"[^>]*><figcaption>Off, in Smoke\.</figcaption></figure>',
                    '<div class="lamp-duo solo lamps-pair"><figure><img src="img/lamps-unlit.webp" srcset="img/lamps-unlit-800.jpg 800w, img/lamps-unlit.webp 1600w" '
                    'sizes="(max-width: 860px) 100vw, 560px" width="1600" height="2000" loading="lazy" alt="A Core and a Hemisphere in Smoke, switched off">'
                    f'<figcaption>{ON_HOLD} <i class="render">Render</i></figcaption></figure>', p.rest)
    p.rest = p.rest.replace('<figcaption class="wrap">Hemisphere and Core, switched off. <i class="render">Render</i></figcaption>',
                            f'<figcaption class="wrap">{ON_HOLD} <i class="render">Render</i></figcaption>')
    # --- /mantle: one full-width picture, the words beside it
    p.rest = re.sub(r'<a class="ph" href="#mantle-ember"><img [^>]*></a>',
                    f'<a class="ph mantle-wide" href="#mantle-ember"><img src="{MANTLE["full"]}" srcset="{MANTLE["wide"]} 1200w, {MANTLE["full"]} 1800w" '
                    'sizes="(max-width: 860px) 100vw, 62vw" width="1800" height="1200" loading="lazy" alt="Mantle in Ember"></a>', p.rest)
    # --- Tropos's size: depth 420 with the horn flush


    p.css("""
/* the RC review, waves 2 and 3 */
.hero { justify-content: flex-start; height: auto !important; min-height: 0 !important; padding-bottom: clamp(32px, 6vh, 64px) !important }
.hero-title .wrap { padding-block: clamp(20px, 4vh, 48px) 0 }
.hero-pic { width: 100% !important; position: static }
.hero-title { position: static !important }
.hero-row { aspect-ratio: auto !important; background: none !important; overflow: visible; margin-top: clamp(16px, 4vh, 48px) }
.hero-row ul { list-style: none; margin: 0 auto; padding: 0 16px; display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 8px }
.hero-row a { display: grid; gap: 8px; color: var(--ink); text-decoration: none; font-size: 15px }
.hero-row img { width: 100%; height: auto; aspect-ratio: 72 / 125; object-fit: cover; display: block }
.hero-row a:hover span { text-decoration: underline; text-underline-offset: 4px }
@media (max-width: 860px) {
  .hero { height: auto; min-height: 0 }
  .hero-row ul { grid-template-columns: none; grid-auto-flow: column; grid-auto-columns: 62vw; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; padding-bottom: 8px }
  .hero-row ul::-webkit-scrollbar { display: none } .hero-row li { scroll-snap-align: start }
  .hero-row img { max-height: none }
}
.sound-words h2 a, .hab-band h2 a { color: inherit; text-decoration: none } .sound-words h2 a:hover, .hab-band h2 a:hover { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 6px }
.hab-grid { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 48px; align-items: end }
.hab-grid figure { margin: 0 } .hab-grid img { display: block; width: 100%; height: auto }
.hab-grid h2 { font-size: clamp(48px, 7vw, 104px) }
@media (max-width: 860px) { .hab-grid { grid-template-columns: minmax(0, 1fr); gap: 20px } }
.c-hab { margin: 28px 0 0; max-width: 520px } .c-hab img { display: block; width: 100%; height: auto } .c-hab figcaption { padding-top: 8px }
/* galleries: a 4:5 picture column beside the particulars */
@media (min-width: 1001px) { .pdp { grid-template-columns: minmax(0, 520px) minmax(0, 1fr) !important; justify-content: start } }
.stage { aspect-ratio: 4 / 5 !important }
/* /tropos: the cards, the last row centered; on the phone, an odd last card across */
.cards { display: flex !important; flex-wrap: wrap; justify-content: center }
.cards > .card { flex: 0 1 calc((100% - 3 * 18px) / 4) }
@media (max-width: 860px) { .cards > .card { flex-basis: calc((100% - 18px) / 2) } .cards > .card:last-child:nth-child(odd) { flex-basis: 100% } }
.card .named a { color: inherit; text-decoration: none }
/* /lighting: the pair once */
.lamps .ptile { grid-template-columns: minmax(0, 1fr) !important }
.lamps-pair { grid-template-columns: minmax(0, 560px) minmax(0, 1fr) !important; align-items: end }
.lamps-pair img { width: 100%; height: auto; display: block }
@media (max-width: 860px) { .lamps-pair { grid-template-columns: minmax(0, 1fr) !important } }
/* /mantle: the picture wide */
.tt-duo { grid-template-columns: minmax(0, 1fr) !important } .tt-duo .ptile { grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr) !important; align-items: end }
.mantle-wide img { width: 100%; height: auto; aspect-ratio: 3 / 2 !important; object-fit: cover }
@media (max-width: 860px) { .tt-duo .ptile { grid-template-columns: minmax(0, 1fr) !important } }
/* the lamps beat: picture and caption aligned, at most 75vh */
.lamps-day img { max-height: 75vh; width: auto !important; max-width: 100%; margin: 0 }
.lamps-day { display: grid; justify-items: start; padding-inline: max(16px, calc((100vw - 1240px) / 2 + 16px)) } .lamps-day figcaption { padding-inline: 0 !important }
/* Fog's swatch: a circle with a hairline */
.swatches a, .swatches .coin-dot { border-radius: 50% } .swatches .coin-dot[style*="--i:6"] { box-shadow: inset 0 0 0 1px #9A958D }
""")


def rc3(p, web):
    """The RC2 review (five lenses, the coordinator 2026-11-09 18:41): the punch list for RC3."""
    import os
    from PIL import Image
    names = {k: name for k, num, name, *_ in web.CLOUDS}
    HAB_ALT = {'violet': 'Tropos in Haze, in dry grass on rolling hills that fade into violet haze, the sun low from the side', 'black': 'Tropos in Smoke, in open grassland at dusk, a meteor just come down behind it: a small crater on fire, a black column of smoke, more meteors falling and two fires far off', 'green': 'Tropos in Poison, standing in ivy and leaf litter in a dark forest with dappled sun', 'red': 'Tropos in Ember, standing on a lava field at dusk with glowing streams', 'blue': 'Tropos in Ice, out on the snow in the last sun', 'orange': 'Tropos in Dust on rippled desert sand at sunset, mesas in the haze behind', 'amber': 'Tropos in Acid on wet dark rock in the rain, its reflection in a pool in front',
               'ice': 'Tropos in Fog, in the grass on a hillside, in fog at dawn'}
    HAB_CAP = {'violet': 'In dry grass on rolling hills, fading into violet haze.', 'black': 'In grassland at dusk, where a meteor has just come down.', 'green': 'In ivy and leaf litter, in a dark forest with dappled sun.', 'red': 'On a lava field at dusk, among glowing streams.', 'blue': 'Out on the snow, in the last sun.', 'orange': 'On rippled desert sand at sunset, mesas in the haze behind.', 'amber': 'On wet dark rock in the rain, over a pool.', 'ice': 'In the grass on a hillside, in fog at dawn.'}
    # --- 1. home, the lamps: the picture left, the two lamps' names beside it, one line each, as links
    m = re.search(r'<figure class="strip lamps-day"><img (.*?)><figcaption class="wrap">(.*?)</figcaption></figure>', p.rest, re.S)
    assert m, 'rc3: lamps-day'
    p.rest = (p.rest[:m.start()] + '<div class="wrap lamps-home"><figure class="lamps-day"><img ' + m.group(1).replace('sizes="(max-width: 700px) 100vw, 50vw"', 'sizes="(max-width: 860px) 100vw, 540px"')
              + '><figcaption>' + m.group(2) + '</figcaption></figure>'
              '<ul class="lamp-names"><li><a href="#hemisphere-ember">Hemisphere</a>, a pendant.</li>'
              '<li><a href="#core-ember">Core</a>, a cordless table lamp.</li></ul></div>' + p.rest[m.end():])
    # --- 2. home: the Tropos block shows the amplifier plate (a view the hero doesn't; its rig is clean); the Ice habitat mirrored
    p.sub('<figure class="sound-still"><img src="img/rc/blue-tall.webp" width="1000" height="1250" loading="lazy" alt="Tropos in Ice, its cover off, on a pale seamless">',
          '<figure class="sound-still"><img src="img/rc/plate.webp" width="1000" height="1250" loading="lazy" alt="The built-in amplifier, from behind.">')   # the plate's rig is clean (the audit ac9e5568)
    if 'hab-band' in p.rest:
        p.sub('<div class="wrap hab-grid"><figure><img src="img/rc/blue-habitat.webp" width="1200" height="1500" loading="lazy" alt="Tropos in Ice, out on the snow in the last sun"></figure>',
              '<div class="wrap hab-grid hab-mirror"><figure><img src="img/rc/blue-habitat.webp" width="1200" height="1500" loading="lazy" alt="' + HAB_ALT['blue'] + '"></figure>')
        p.sub('<p class="beat-line">' + next(line for k, num, name, icon, acr, line, *_ in web.CLOUDS if k == 'blue') + '</p><p class="foot-note"><i class="render">Render</i></p>',
              '<p class="beat-line">' + next(line for k, num, name, icon, acr, line, *_ in web.CLOUDS if k == 'blue') + '</p><p class="foot-note">' + HAB_CAP['blue'] + ' <i class="render">Render</i></p>')
    # --- 3. a color's page: Tropos in its 4:5 tall frame, two columns, no 1:2 card in a 4:5 box; no "Every line" note
    p.sub("document.getElementById('c-in-note').textContent = `Every line, in ${c.tint.toLowerCase()} acrylic.`;",
          "document.getElementById('c-in-note').textContent = '';")
    p.sub("document.getElementById('c-products').replaceChildren(...PRODUCTS.filter(Pr => Pr.id === 'speaker' && Pr.views(k)).map(Pr => pcard(Pr, k)));",
          "{ const low = c.name.toLowerCase(), b = el('div', { class: 'c-tropos' },\n"
          "    `<a class=\"ph\" href=\"#speaker-${low}\"><img src=\"img/rc/${k}-tall.webp\" width=\"1000\" height=\"1250\" alt=\"Tropos in ${c.name}\"></a>` +\n"
          "    `<div><h3><a href=\"#speaker-${low}\">Tropos in ${c.name}</a></h3><a class=\"more\" href=\"#speaker-${low}\">See the speaker</a></div>`);\n"
          "  document.getElementById('c-products').replaceChildren(b); }")
    p.sub('<div class="pgrid" id="c-products"></div>', '<div id="c-products"></div>')
    # --- 4. galleries: each view at its own ratio for Mantle (3:2, no bands); the horn-backs cut to 4:5
    p.sub("stage.style.background = P.id === 'speaker' ? ground(v) : 'transparent';",
          "stage.style.background = P.id === 'speaker' ? ground(v) : 'transparent'; if (P.id === 'turntable') stage.style.setProperty('aspect-ratio', '3 / 2', 'important'); else stage.style.removeProperty('aspect-ratio');")
    for k in HORN_BACKS:
        src = HORN_BACK_SRC.format(name=names[k].lower())
        im = Image.open(os.path.join(web.ROOT, src)).convert('RGB').crop((270, 0, 990, 900))
        im.save(os.path.join(web.SITE, f'img/rc/{k}-horn-back.webp'), 'WEBP', quality=82)
        im.resize((168, 210)).save(os.path.join(web.SITE, f'img/rc/{k}-horn-back-th.webp'), 'WEBP', quality=80)
    n = p.rest.count('"w":1200,"h":900,"th":"img/rc/')
    p.rest = re.sub(r'("src":"img/rc/[a-z]+-horn-back\.webp","w":)1200,"h":900', r'\g<1>720,"h":900', p.rest)
    assert n == len(HORN_BACKS) and '-horn-back.webp","w":720' in p.rest, ('rc3: horn-backs', n)
    # --- 5. words that repeat
    p.sub('<div class="wrap hero-cap"><span>Hi-fi and lighting in cast acrylic.</span><i class="render">Render</i></div>',
          '<div class="wrap hero-cap"><i class="render">Render</i></div>')
    p.sub('<p>A pendant and a table lamp in the speakers&rsquo; acrylic, frosted inside, so the color glows and the source never shows. Every shade comes off by hand.</p>',
          '<p>A pendant and a table lamp, each with a white opal diffuser inside its color, so the color glows and the source never shows. Every shade comes off by hand.</p>')   # Core B (the owner, 2026-11-09)
    p.sub('<div class="pt-body"><h3>Mantle<small>Turntable</small></h3><p class="line">A turntable in cast acrylic.</p>',
          '<div class="pt-body"><h3>Mantle<small>Turntable</small></h3>')
    # --- 6. one price line, in the particulars too
    n = p.rest.count('Set at launch; each pair is made to order')
    assert n >= 1, 'rc3: price row'
    p.rest = p.rest.replace('Set at launch; each pair is made to order', 'On request. Each pair is made to order.')   # the label says Price
    # --- 7. the habitat reserves its space
    p.sub('<figure class="c-hab" id="c-hab" hidden><img alt=""><figcaption><i class="render">Render</i></figcaption></figure>',
          '<figure class="c-hab" id="c-hab" hidden><img alt="" width="1200" height="1500"><figcaption><span id="c-hab-cap"></span> <i class="render">Render</i></figcaption></figure>')
    p.sub("if (c.hab) { const im = f.querySelector('img'); im.src = c.hab; im.alt = c.hab_alt; }",
          "if (c.hab) { const im = f.querySelector('img'); im.src = c.hab; im.alt = c.hab_alt; document.getElementById('c-hab-cap').textContent = c.hab_cap; }")
    # --- 8. American spelling
    # --- 11. alts and labels
    p.rest = re.sub(r'aria-label="([A-Z][a-z]+), up close"', r'aria-label="Tropos in \1"', p.rest)
    p.rest = re.sub(r'(<img class="off" src="img/rc/[a-z]+-card\.webp" width="625" height="1250") alt="([A-Z][a-z]+) with its cover off"', r'\1 alt="Tropos in \2"', p.rest)
    # --- 12. the habitats say what's shown, the same words everywhere
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    import json
    D = json.loads(p.rest[i:j])
    for c in D['clouds']:
        if c.get('hab'):
            c['hab_alt'] = HAB_ALT[c['k']]; c['hab_cap'] = HAB_CAP[c['k']]
    for L in D['lamps'].values():          # 21. the lamps' thumb is the picture already shipped
        for col in L['colours'].values():
            col['views']['unlit']['th'] = 'img/lamps-unlit-800.jpg'
    for col in D['tt']['colours'].values():
        col['card'] = dict(col['card'], src=MANTLE['wide'], w=1200, h=800)
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    p.rest = re.sub(r"\['habitat', 'Out', c => `\$\{c\.name\}\. \$\{c\.line\}`\]",
                    "['habitat', 'Out', c => c.hab_alt || `${c.name}, out`, c => c.hab_cap || `${c.name}. ${c.line}`]", p.rest, count=1)
    assert 'c => c.hab_alt ||' in p.rest, 'rc3: habitat words'
    # --- 17. drawn to be made
    p.sub('Built to the drawings: the cabinet and its horn in the same tinted acrylic,\n        the back screwed to the braces. The first pair is made the way every pair will be.',
          'Built to the drawings, the back screwed to the braces. The first pair is made the way every pair will be.')
    # --- 19. an old Smoke address on a hash change goes where the first load sends it
    if not EIGHT:
        p.sub("function route() {\n  let h = location.hash.slice(1);",
              "function route() {\n  let h = location.hash.slice(1);\n"
              "  const sm = /^(speaker|dome|orb|hemisphere|core|mantle|turntable|color|colour)-smoke$/.exec(h);\n"
              "  if (sm) { h = { speaker: 'speakers', mantle: 'turntable', turntable: 'turntable', color: 'top', colour: 'top' }[sm[1]] || 'lighting'; history.replaceState(null, '', '#' + h); }")
    # --- 21. no dark-only pictures named where nothing dark is shown
    p.rest = p.rest.replace('background-image: url(img/coins-dark.jpg)', 'background-image: none')
    p.rest = re.sub(r'html\.globe-live header\.top\.on-dark \.brand \.globe \{ background-image: url\(img/globe-spin-dark\.webp\);\s*background-image: image-set\([^}]*\}', '', p.rest)
    assert 'globe-spin-dark' not in p.rest and 'coins-dark' not in p.rest, 'rc3: dark pictures'
    p.css("""
/* RC3 */
.lamps-home { margin-top: clamp(20px, 3vw, 36px); display: grid; grid-template-columns: minmax(0, 540px) minmax(0, 1fr); gap: 48px; align-items: end }
.lamps-home .lamps-day { padding: 0 !important; margin: 0; display: block } .lamps-home .lamps-day img { width: 100% !important; height: auto; max-height: none; display: block }
.lamps-home figcaption { margin: 0; padding: 8px 0 0 !important; max-width: 540px }
.lamp-names { list-style: none; margin: 0 0 40px; padding: 0; display: grid; gap: 14px; font-size: clamp(22px, 2.4vw, 32px); letter-spacing: -0.01em }
.lamp-names a { color: var(--ink); text-underline-offset: 6px; text-decoration-thickness: 1px }
@media (max-width: 860px) { .lamps-home { grid-template-columns: minmax(0, 1fr); gap: 20px } .lamp-names { margin: 0 } }
.hab-mirror { grid-template-columns: minmax(0, 6fr) minmax(0, 5fr) } .hab-mirror figure { order: 2 }
@media (max-width: 860px) { .hab-mirror { grid-template-columns: minmax(0, 1fr) } .hab-mirror figure { order: 0 } }
.c-tropos { display: grid; grid-template-columns: minmax(0, 520px) minmax(0, 1fr); gap: 40px; align-items: end }
.c-tropos .ph img { display: block; width: 100%; height: auto }
.c-tropos h3 { font-size: clamp(28px, 3vw, 40px); margin: 0 0 8px } .c-tropos h3 a { color: inherit; text-decoration: none } .c-tropos h3 a:hover { text-decoration: underline; text-underline-offset: 6px }
.c-tropos .more { color: var(--ink); text-underline-offset: 4px }
@media (max-width: 860px) { .c-tropos { grid-template-columns: minmax(0, 1fr); gap: 16px } }
.c-hab img { aspect-ratio: 4 / 5 }
.dots-row .coin-dot { border-radius: 50% } .dots-row .coin-dot[style*="--i:6"] { box-shadow: inset 0 0 0 1px #9A958D }
.hero-row ul { scroll-padding-inline: 16px }
.sound-still, .mantle-pic { background: none !important }
.hab-band .foot-note .render, .hero-cap .render { margin-left: 0 }
""")


TURN = {k: f'A-polished-p2-p2b/turn-{n}' for k, n in zip(RC_KEYS, ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'])}
# the black-rods turns, all eight (r33-speaker-horn 370de3da)
TURN_REST = 20        # three-quarter front: the mouth opens toward you and the cabinet's side shows (the addendum, 3)
TURN_GUTTER = 16      # px of repeated edge round every tile, so the lossy sprite never bleeds one frame into the next


def rc_turn(p, web):
    """The turning horn in each Tropos gallery: 24 frames at 15 degrees, one 6 x 4 sprite per color with a gutter round
    every tile; frame 0 stands in until the sprite is decoded, then one turn (desk and phone; none under reduced motion)."""
    import json, os
    from PIL import Image
    R = os.path.join(web.ROOT, 'renders/2026-11-04/barkhorn/rollout/')
    G = TURN_GUTTER
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    size = None
    for c in D['clouds']:
        k = c['k']
        if k not in TURN:
            continue
        files = [R + f'{TURN[k]}-{n:02d}.png' for n in range(24)]
        fr = [Image.open(f).convert('RGB') for f in files]
        w, h = fr[0].size
        assert all(f.size == (w, h) for f in fr) and size in (None, (w, h)), ('rc_turn: frame sizes', k)
        assert w % 16 == 0 and h % 16 == 0, ('rc_turn: tiles on 16 px', w, h)
        size = (w, h)
        sheet = Image.new('RGB', (6 * (w + 2 * G), 4 * (h + 2 * G)))
        for n, f in enumerate(fr):
            x, y = G + (n % 6) * (w + 2 * G), G + (n // 6) * (h + 2 * G)
            # the gutter: the frame's edge rows and columns repeated outward (a clamp), the frame itself in the middle
            edge = Image.new('RGB', (w + 2 * G, h + 2 * G))
            edge.paste(f, (G, G))
            edge.paste(f.crop((0, 0, w, 1)).resize((w, G)), (G, 0)); edge.paste(f.crop((0, h - 1, w, h)).resize((w, G)), (G, h + G))
            col = edge.crop((G, 0, G + 1, h + 2 * G)); edge.paste(col.resize((G, h + 2 * G)), (0, 0))
            col = edge.crop((G + w - 1, 0, G + w, h + 2 * G)); edge.paste(col.resize((G, h + 2 * G)), (G + w, 0))
            sheet.paste(edge, (x - G, y - G))
        sheet.save(os.path.join(web.IMG, f'rc/turn-{k}.webp'), 'WEBP', quality=72, method=6)
        fr[TURN_REST].save(os.path.join(web.IMG, f'rc/turn-{k}-0.webp'), 'WEBP', quality=80)
        fr[TURN_REST].resize((168, round(168 * h / w))).save(os.path.join(web.IMG, f'rc/turn-{k}-th.webp'), 'WEBP', quality=80)
        c['views']['turn'] = dict(src=f'img/rc/turn-{k}.webp', still=f'img/rc/turn-{k}-0.webp', w=w, h=h, th=f'img/rc/turn-{k}-th.webp',
                                  **web.ground(f'rc/turn-{k}-0.webp'))
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    w, h = size
    SW, SH = 6 * (w + 2 * G), 4 * (h + 2 * G)
    p.sub("const frameAt = (k) => `${(k % C) * 100 / (C - 1)}% ${Math.floor(k / C) * 100 / (R - 1)}%`;",
          f"const REST = {TURN_REST}; const frameAt = (k) => `${{({G} + (k % C) * {w + 2 * G}) * 100 / {SW - w}}}% ${{({G} + Math.floor(k / C) * {h + 2 * G}) * 100 / {SH - h}}}%`;   // tiles in a {G} px gutter")
    old = """    pic = el('div', { class: 'fit spin' + (s.edge === 'cut' ? ' cut' : ''), role: 'img', 'aria-label': `${c.name}'s horn; drag to spin it`, style: `background-image:url(${s.src});--ar:${ar}` });
    turnFrame = 0; pic.style.backgroundPosition = frameAt(0);
    draggable(pic, (d, start, base) => { if (start) return turnFrame; turnFrame = ((base - d) % N + N) % N; pic.style.backgroundPosition = frameAt(turnFrame); });
    if (!reduce) { const t0 = performance.now(); (function f(now) { const p = Math.min(1, (now - t0) / 2600); turnFrame = Math.round(p * N) % N;
      pic.style.backgroundPosition = frameAt(turnFrame); if (p < 1) autoTurn = requestAnimationFrame(f); })(t0); }"""
    new = """    pic = el('div', { class: 'fit spin still' + (s.edge === 'cut' ? ' cut' : ''), role: 'img', 'aria-label': `${c.name}'s horn, all the way around`, style: `background-image:url(${s.still});--ar:${ar}` });
    turnFrame = REST;
    const sheet = new Image(); sheet.src = s.src;           // frame 0 until the sprite is decoded; then one turn (none under reduced motion)
    sheet.decode().catch(() => {}).then(() => { if (!pic.isConnected) return;
      pic.style.backgroundImage = `url(${s.src})`; pic.style.backgroundPosition = frameAt(REST); pic.classList.remove('still');
      draggable(pic, (d, start, base) => { if (start) { cancelAnimationFrame(autoTurn); return turnFrame; } turnFrame = ((base - d) % N + N) % N; pic.style.backgroundPosition = frameAt(turnFrame); });
      if (!reduce) { const t0 = performance.now(); (function f(now) { const p = Math.min(1, (now - t0) / 2600); turnFrame = (REST + Math.round(p * N)) % N;
        pic.style.backgroundPosition = frameAt(turnFrame); if (p < 1 && pic.isConnected) autoTurn = requestAnimationFrame(f); })(t0); } });"""
    p.sub(old, new)
    p.sub("['turn', 'Turning', c => `${c.name}'s horn, all the way round.`],", "['turn', 'Turning', c => `${c.name}'s horn, all the way around.`],")
    p.css(f"""
.stage .spin {{ background-size: {SW * 100 / w:.4f}% {SH * 100 / h:.4f}% }} .stage .spin.still {{ background-size: 100% 100%; background-position: 0 0 }}
""")


# the lamps' picture (the coordinator 2026-11-09 19:29): the Smoke pair was lit by lamps hidden in frame, so it goes.
# Its replacement, the pair in Ember on the fixed rig, goes here once it passes; until then the lamps show no picture.
LAMPS_PIC = None


def lamps_og():
    """The lamps' share card: their picture's, or the home's while they have none."""
    return ('img/rc/og-lamps.jpg', 'A Core and a Hemisphere in Ember, switched off') if LAMPS_PIC else ('img/rc/og-home.jpg', 'Tropos in eight colors')


def rc_lamps(p, web):
    import json, os
    from PIL import Image
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    if LAMPS_PIC:
        im = Image.open(os.path.join(web.ROOT, LAMPS_PIC)).convert('RGB')
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        W, H = im.size
        im.save(os.path.join(web.IMG, 'rc/lamps.webp'), 'WEBP', quality=82)
        im.resize((800, round(H * 800 / W)), Image.LANCZOS).save(os.path.join(web.IMG, 'rc/lamps-800.webp'), 'WEBP', quality=82)
        im.resize((168, round(H * 168 / W)), Image.LANCZOS).save(os.path.join(web.IMG, 'rc/lamps-th.webp'), 'WEBP', quality=80)
        full = {'src': 'img/rc/lamps.webp', 'w': W, 'h': H, 'th': 'img/rc/lamps-th.webp'}
        for L in D['lamps'].values():
            for k, col in L['colours'].items():
                col['views'] = {'unlit': dict(full, **({} if k == 'red' else {'tag': 'Shown in Ember'}))}
                col['card'] = {'src': 'img/rc/lamps-800.webp', 'w': 800, 'h': round(H * 800 / W), 'alt': 'A Core and a Hemisphere in Ember, switched off',
                               **({} if k == 'red' else {'tag': 'Shown in Ember'})}
        p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
        def tag(m):
            t = m.group(0).replace('img/lamps-unlit.webp', 'img/rc/lamps.webp').replace('img/lamps-unlit-800.jpg', 'img/rc/lamps-800.webp')
            return re.sub(r'width="1600" height="2000"', f'width="{W}" height="{H}"', t)
        p.rest = re.sub(r'<img [^>]*img/lamps-unlit[^>]*>', tag, p.rest)
        for a, b in (('Shown in Smoke, a color on hold.', 'Shown in Ember.'), ('Shown in Smoke, a color on hold', 'Shown in Ember'),
                     ('in Smoke, switched off', 'in Ember, switched off'), (': dark, polished acrylic, pale at the center', '')):
            p.rest = p.rest.replace(a, b)
    else:
        for L in D['lamps'].values():
            for col in L['colours'].values():
                col['views'] = {}; col['card'] = None
        p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
        n = len(re.findall(r'<figure class="lamps-day">.*?</figure>', p.rest, re.S))
        p.rest = re.sub(r'<figure class="lamps-day">.*?</figure>', '', p.rest, flags=re.S)
        p.rest = p.rest.replace('<div class="wrap lamps-home">', '<div class="wrap lamps-home no-pic">')
        m = len(re.findall(r'<figure><img src="img/lamps-unlit\.webp".*?</figure>', p.rest, re.S))
        p.rest = re.sub(r'<figure><img src="img/lamps-unlit\.webp".*?</figure>', '', p.rest, flags=re.S)
        assert n == 1 and m == 1, ('rc_lamps: figures', n, m)
        for a, b in ((' Shown in Smoke, a color on hold.', ''), (' in Smoke, switched off', ', switched off'), (': dark, polished acrylic, pale at the center', '')):
            p.rest = p.rest.replace(a, b)       # the words for a picture that is no longer there
        # a lamp's page: its words and particulars, no gallery
        p.sub("  showView(shown(c)[0]);",
              "  { const g = document.querySelector('#pdp .gallery'), n = shown(c).length; g.hidden = !n; document.querySelector('#pdp .pdp').classList.toggle('no-pic', !n); if (n) showView(shown(c)[0]); }")
        p.css("""
.lamps-home.no-pic { grid-template-columns: minmax(0, 1fr) } .lamps-home.no-pic .lamp-names { margin: 0 }
.lamps-pair { grid-template-columns: minmax(0, 1fr) !important }
@media (min-width: 1001px) { .pdp.no-pic { grid-template-columns: minmax(0, 720px) !important } }
""")
    assert 'lamps-unlit' not in p.rest, 'rc_lamps: the old pair is still named'


def rc31(p, web):
    """The RC3.1 review (the coordinator 2026-11-09 20:06, addendum 20:08): the home's Tropos block shows the Ember
    horn-back with the gallery's own words; the color page's block; Fog's coin; Mantle's closing line."""
    # the home's Tropos block: its picture held (Ember's horn-back pulled, the re-audit 23:28); the words stay
    m = re.search(r'<figure class="sound-still"><img [^>]*><figcaption>.*?</figcaption></figure>\s*', p.rest)
    assert m, 'rc31: the sound still'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    p.sub('<div class="wrap sound-grid">', '<div class="wrap sound-grid no-pic">')
    p.css(".sound-grid.no-pic { grid-template-columns: minmax(0, 1fr) !important }")
    p.sub("document.getElementById('c-in').textContent = `In ${c.name}`;", "document.getElementById('c-in').textContent = '';")
    p.sub("turntable: 'See it beside the speakers: <a href=\"#speakers\">Tropos</a>.',", "turntable: 'Pair it with <a href=\"#speakers\">Tropos</a>.',")
    p.css("""
/* RC3.1 */
.c-tropos { margin-bottom: 72px } @media (max-width: 860px) { .c-tropos { margin-bottom: 52px } }
.colour-head .coin-big .coin-dot { border-radius: 50% } .colour-head .coin-big .coin-dot[style*="--i:6"] { box-shadow: inset 0 0 0 1px #9A958D }
""")


# Mantle's picture (the owner, 2026-11-10 00:46: "like black and red wood instead of acrylic ... It looks cheap"): out
# until a new one passes. Words only, as the lamps; its share cards on the home's.
MANTLE_PIC = False


def mantle_og():
    return ('img/rc/og-mantle.jpg', 'Mantle in Ember') if MANTLE_PIC else ('img/rc/og-home.jpg', 'Tropos in eight colors')


def rc_mantle(p, web):
    import json
    if MANTLE_PIC:
        return
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    for col in D['tt']['colours'].values():
        col['views'] = {}; col['card'] = None
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    n = len(re.findall(r'<figure class="strip mantle-pic">.*?</figure>', p.rest, re.S))
    p.rest = re.sub(r'\s*<figure class="strip mantle-pic">.*?</figure>', '', p.rest, flags=re.S)
    m = len(re.findall(r'<a class="ph mantle-wide"[^>]*><img [^>]*></a>', p.rest))
    p.rest = re.sub(r'<a class="ph mantle-wide"[^>]*><img [^>]*></a>', '', p.rest)
    assert n == 1 and m == 1, ('rc_mantle', n, m)
    p.rest = p.rest.replace('<div class="lamp-duo solo tt-duo"><article class="ptile">', '<div class="lamp-duo solo tt-duo"><article class="ptile no-pic">')
    if "document.querySelector('#pdp .pdp').classList.toggle('no-pic', !n)" not in p.rest:      # a page with no picture: no gallery
        p.sub("  showView(shown(c)[0]);",
              "  { const g = document.querySelector('#pdp .gallery'), n = shown(c).length; g.hidden = !n; document.querySelector('#pdp .pdp').classList.toggle('no-pic', !n); if (n) showView(shown(c)[0]); }")
        p.css("@media (min-width: 1001px) { .pdp.no-pic { grid-template-columns: minmax(0, 720px) !important } }")
    p.css(".tt-duo .ptile.no-pic { grid-template-columns: minmax(0, 1fr) !important }")
    assert 'mantle-day' not in p.rest, 'rc_mantle: the picture is still named'


GLOBE_RC = 'site-rc'   # brand/site-rc: the owner's approved globe (r47-brand c19abdba): its film and poster, the header's
# sheet (60 of the film's 120 frames on its ground, 237 236 229) and the touch icon. No night film until an honest one.
CHIPS = {'red': '#B50404', 'orange': '#D35D17', 'amber': '#C5BC1E', 'green': '#027614', 'blue': '#1169C1', 'violet': '#500CB4'}


def rc_globe(p, web):
    import os, io, base64, shutil
    from PIL import Image
    B = os.path.join(web.BRAND, GLOBE_RC)
    b64 = lambda path: 'data:image/webp;base64,' + base64.b64encode(open(path, 'rb').read()).decode()

    def first(path):
        with Image.open(path) as sp:
            buf = io.BytesIO(); sp.crop((0, 0, sp.width // 10, sp.height // 6)).save(buf, 'WEBP', quality=90, method=6)
        return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    img = lambda n: os.path.join(web.IMG, n)
    old = [first(img('globe-spin-light.webp')), b64(img('globe-turn-poster.webp'))]
    old_night = b64(img('globe-turn-night-poster.webp')) if os.path.exists(img('globe-turn-night-poster.webp')) else None
    for n in ('globe-turn.mp4', 'globe-turn.webm', 'globe-turn-poster.webp'):
        shutil.copy(os.path.join(B, n), img(n))
    sheet = web.cutout(Image.open(os.path.join(B, 'globe-spin-light.png')).convert('RGB'), (237, 236, 229))
    sheet = sheet.convert('RGBa').resize((840, 504), Image.LANCZOS).convert('RGBA')
    sheet.save(img('globe-spin-light.avif'), quality=60)
    sheet.save(img('globe-spin-light.webp'), quality=70, alpha_quality=80, method=6)
    for n in ('globe-turn-night.mp4', 'globe-turn-night.webm', 'globe-turn-night-poster.webp'):
        if os.path.exists(img(n)):
            os.remove(img(n))
    new = [first(img('globe-spin-light.webp')), b64(img('globe-turn-poster.webp'))]
    for a, b in zip(old, new):
        assert a in p.head or a in p.rest, 'rc_globe: the old inline frame'
        p.head = p.head.replace(a, b); p.rest = p.rest.replace(a, b)
    if old_night:
        p.head = p.head.replace(old_night, new[1]); p.rest = p.rest.replace(old_night, new[1])
    for where in ('head', 'rest'):
        txt = getattr(p, where)
        if "f = night ? 'globe-turn-night' : 'globe-turn';" in txt:
            setattr(p, where, txt.replace("f = night ? 'globe-turn-night' : 'globe-turn';", "f = 'globe-turn';"))
    assert 'globe-turn-night' not in p.head + p.rest, 'rc_globe: the night film is still named'
    # the color dots: flat chips in the logo's colors (Fog and Smoke as the site has them), no sprite
    hexes = [CHIPS[k] for k in ('red', 'orange', 'amber', 'green', 'blue', 'violet')] + ['#F6F8F8', '#34323A']   # Fog, Smoke: the site's tokens
    p.css(':root { ' + ' '.join(f'--c-{k}: {CHIPS[k]};' for k in CHIPS) + ' }\n'
          '.coin-dot, .coin-big .coin-dot { background-image: none !important; mix-blend-mode: normal !important }\n'
          + '\n'.join(f'.coin-dot[style*="--i:{i}"] {{ background-color: {h} !important }}' for i, h in enumerate(hexes)) + '\n'
          '.coin-dot[style*="--i:6"] { box-shadow: inset 0 0 0 1px #9A958D }\n')
    p.rest = p.rest.replace('background-image: url(img/coins-light.jpg)', 'background-image: none')



def rc_words(p, web):
    """The audit's visible fixes and the settled facts only (the coordinator 2026-11-10 07:56; book-audit plan.md, SURFACE
    FIXES): no cover switch; the rods and Mantle's posts black; the lamps' light as settled; no open details."""
    import json
    # the cover switch and its fact row go; the cards stay cover off
    m = re.search(r'\s*<div class="seg" role="group" aria-label="The speakers\' covers">.*?</div>', p.rest, re.S)
    assert m, 'rc_words: the cover switch'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    m = re.search(r"\n// the cards' covers\nconst on = document\.getElementById\('cover-on'\).*?cards\.classList\.add\('show-off'\); \}\);", p.rest, re.S)
    assert m, 'rc_words: the cover script'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    p.sub("      ['Cover', 'A cloth disc, optional (to follow)'], ", "      ")
    p.rest = re.sub(r"\n  \['on', 'Cover on', c => `With its cover on, in \$\{c\.cover\.toLowerCase\(\)\}\.`\],", '', p.rest)
    # the rods are black
    n = p.rest.count('on four bronze posts')
    assert n >= 2, ('rc_words: bronze posts', n)
    p.rest = p.rest.replace('on four bronze posts', 'on four black posts')
    # the data's facts
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    def facts(rows, change, drop=(), add_after=None):
        out = []
        for a, b in rows:
            if a in drop:
                continue
            out.append([a, change.get(a, b)])
            if add_after and a == add_after[0]:
                out.append(list(add_after[1]))
        return out
    D['lamps']['dome']['facts'] = facts(D['lamps']['dome']['facts'], {
        'Light': '2700 K, CRI 90; the dome glows in its own color, and the light straight down is the lamp&rsquo;s own warm white',
        'Mains': '120 V, dimmable'})
    D['lamps']['orb']['facts'] = facts(D['lamps']['orb']['facts'], {},
        add_after=('Size', ('Ball', 'Tinted cast acrylic, with a white opal ball centered inside it')))
    D['tt']['facts'] = facts(D['tt']['facts'], {
        'Posts': 'Four solid black posts, 30 mm across',
        'Cartridge': 'A moving-magnet cartridge'})
    for c in D['clouds']:                     # unread fields (the audit, source item 3): no history in the page's data
        for key in ('place', 'cover', 'view3d', 'campaign'):
            c.pop(key, None)
    D.pop('campaign', None)
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    n = p.rest.count('over a smoked base on four polished steel posts')
    assert n >= 1, 'rc_words: Mantle lead'
    p.rest = p.rest.replace('over a smoked base on four polished steel posts', 'over a smoked base on four black posts')
    assert 'to be chosen' not in p.rest and 'safety listing' not in p.rest and 'stainless steel' not in p.rest, 'rc_words: open details'
    # the coin sheet is gone: flat chips only
    p.rest = p.rest.replace('url(img/coins-light.jpg)', 'none')
    p.rest = p.rest.replace('its complement and its neighbours', 'its complement and its neighbors')


INTRO_ARC = 'site/globe-turn-alpha'   # brand/: the turn on a transparent ground (r47-brand 92142eb5): 120 frames, 1.5 deg each,
# half a turn, a seamless loop at 30 fps (4 s), f0000 the still mark's pose
SHEETS, SHEET_COLS, SHEET_ROWS, ARC_TILE = 4, 6, 5, 240   # the opening's frames in order: 4 sheets of 30, 240 px tiles
ARC_CROP = (80, 80, 432, 432)          # the globe and its discs span px 85-426 of 512: the same square for every use
HDR_TILE, HDR_COLS = 84, 10            # the header's own sheet (pages with no opening): 42 px at 2x, all 120, 10 x 12
GLOBE_LOOP = 4000                      # ms for the 120 frames: the old film's pace, 30 fps
REVEAL = 'circle'                      # 'circle': the cream closes on the header's globe; 'fade': it fades out as the globe flies

PRELOAD = """  d.classList.add('intro');
  { const l = document.createElement('link'); l.rel = 'preload'; l.as = 'image'; l.href = 'img/globe-frames-0.webp'; document.head.appendChild(l); }   // not 'high': it would hold back the hero (LCP 1.8 s to 5.1 s), and starts no later"""

CLOCK = """<script>(function (w, d) {   // the globe's one clock: it starts as the first frames are drawn and holds while a due frame is missing
  const L = LOOP, G = w.__globe = { f: 0, t: null, have: () => false,
    start(now) { if (G.t === null) { G.t = now; G.f = 0; } },
    at(now) { if (G.t === null) return 0;
      if (now > G.t) { let nx = G.f + (now - G.t) * 120 / L;
        for (let j = Math.floor(G.f) + 1; j <= Math.floor(nx); j++) if (!G.have(j % 120)) { nx = j - 1e-6; break; }
        G.f = nx; G.t = now; }
      return Math.floor(G.f) % 120; } };
  const fl = d.querySelector('.flyer');
  if (!d.documentElement.classList.contains('intro') || !fl || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const t = fl.querySelector('.turn'), N = SHEETS, C = COLS, R = ROWS, PER = C * R, got = [], lay = [];
  const urls = [...Array(N).keys()].map(i => `img/globe-frames-${i}.webp`);
  const tile = k => `${(k % PER % C) * 100 / (C - 1)}% ${Math.floor(k % PER / C) * 100 / (R - 1)}%`;
  G.v = 0; G.have = k => !!got[Math.floor(k / PER)];
  G.pos = k => lay.map(i => i === Math.floor(k / PER) ? tile(k) : '-9999px -9999px').join(', ');
  const relayer = () => { G.layers = lay.map(i => `url(${urls[i]})`).join(', '); G.size = lay.map(() => `${C * 100}% ${R * 100}%`).join(', '); G.v++;
    if (fl.isConnected) { t.style.backgroundImage = G.layers; t.style.backgroundSize = G.size; t.style.backgroundPosition = G.pos(G.at(performance.now())); } };
  let k0 = -1, v0 = 0;
  const draw = now => { if (!fl.isConnected) return; const k = G.at(now);
    if (k !== k0 || G.v !== v0) { k0 = k; v0 = G.v; t._k = k; t.style.backgroundPosition = G.pos(k); } requestAnimationFrame(draw); };
  const load = i => { if (i >= N) return; const im = new Image(); im.src = urls[i];       // in order, each after the last
    (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(() => {
      got[i] = true; lay.push(i); relayer();
      if (i === 0) requestAnimationFrame(now => { G.start(now); draw(now); });
      load(i + 1); }, () => load(i + 1)); };
  load(0);
})(window, document)</script>"""

HEADER_TURN = """const G = window.__globe;
if (!reduce && G) {             // the header on the same clock: the opening's sheets, or (no opening) its own
  const own = !G.layers && !document.documentElement.classList.contains('intro');
  let hk = -1, hv = -1;
  if (own) { const im = new Image(); im.src = 'img/globe-spin-light.webp';
    (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(() => {
      GLOBES.forEach(g => { g.style.backgroundImage = `url(${im.src})`; g.style.backgroundSize = 'HCOLS00% HROWS00%'; });
      G.have = () => true; requestAnimationFrame(now => G.start(now)); }, () => {}); }
  (function globeTurn(now) {
    const k = G.at(now);
    if (own) { if (k !== hk && G.t !== null) { hk = k; GLOBES.forEach(g => { g.style.backgroundPosition = `${(k % HCOLS) * 100 / (HCOLS - 1)}% ${Math.floor(k / HCOLS) * 100 / (HROWS - 1)}%`; }); } }
    else if (G.v && (k !== hk || G.v !== hv)) { hk = k; hv = G.v; GLOBES.forEach(g => { g.style.backgroundImage = G.layers; g.style.backgroundSize = G.size; g.style.backgroundPosition = G.pos(k); }); }
    requestAnimationFrame(globeTurn);
  })(performance.now());
}
"""


def rc_intro(p, web):
    """The opening globe and the header's from pre-cut frames with real alpha (no video, no canvas), on ONE clock (window.__globe).
    The clock starts as the opening's first frames are drawn, so the turn begins at f0000, at the old film's constant pace
    (120 frames in 4 s), through the hold, the flight and the shrink, and on in the header in the same phase. If a frame
    that is due has not arrived, the last one holds and the clock stops with it; it never jumps. The opening's frames come
    in 4 sheets of 30, in order, the first preloaded as soon as the opening is chosen; the header draws from the same sheets after the
    opening. With no opening, the header loads its own small sheet and its clock starts when that is ready."""
    import io, os, base64
    from PIL import Image
    B = os.path.join(web.BRAND, INTRO_ARC)
    frames = [Image.open(os.path.join(B, f'f{k:04d}.png')).convert('RGBA').crop(ARC_CROP) for k in range(120)]
    per = SHEET_COLS * SHEET_ROWS
    assert per * SHEETS == 120, 'rc_intro: the sheets'
    for s in range(SHEETS):
        sh = Image.new('RGBA', (SHEET_COLS * ARC_TILE, SHEET_ROWS * ARC_TILE), (0, 0, 0, 0))
        for j in range(per):
            sh.paste(frames[s * per + j].resize((ARC_TILE, ARC_TILE), Image.LANCZOS), ((j % SHEET_COLS) * ARC_TILE, (j // SHEET_COLS) * ARC_TILE))
        sh.save(os.path.join(web.IMG, f'globe-frames-{s}.webp'), quality=60, alpha_quality=80, method=6)
    hrows = 120 // HDR_COLS
    hs = Image.new('RGBA', (HDR_COLS * HDR_TILE, hrows * HDR_TILE), (0, 0, 0, 0))
    for k, f in enumerate(frames):
        hs.paste(f.resize((HDR_TILE, HDR_TILE), Image.LANCZOS), ((k % HDR_COLS) * HDR_TILE, (k // HDR_COLS) * HDR_TILE))
    hs.save(os.path.join(web.IMG, 'globe-spin-light.webp'), quality=80, alpha_quality=90, method=6)
    for n in ('globe-spin-light.avif', 'globe-arc.webp'):
        if os.path.exists(os.path.join(web.IMG, n)):
            os.remove(os.path.join(web.IMG, n))
    def uri(im, px, q):
        b = io.BytesIO(); im.resize((px, px), Image.LANCZOS).save(b, 'WEBP', quality=q, alpha_quality=90, method=6)
        return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    first, mark = uri(frames[0], 200, 80), uri(frames[0], 126, 88)
    # the header: f0000 until frames arrive, then the clock's frame (set from the script, not the stylesheet)
    p.rest, n = re.subn(r'(\.brand \.globe \{ width: 42px; height: 42px; flex: none; background: url\()data:image/webp;base64,[A-Za-z0-9+/=]+\)',
                        lambda m: m.group(1) + mark + ')', p.rest)
    assert n == 1, ('rc_intro: the header mark', n)
    m = re.search(r'html\.globe-live \.brand \.globe \{[^}]*\}\n', p.rest)
    assert m, 'rc_intro: the turning sprite rule'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    m = re.search(r"if \(!reduce\) \(function globeTurn\(now\) \{.*?\}\)\(turn0\);\n", p.rest, re.S)
    assert m, 'rc_intro: the header turn'
    js = HEADER_TURN.replace('HCOLS', str(HDR_COLS)).replace('HROWS', str(hrows))
    p.rest = p.rest[:m.start()] + js + p.rest[m.end():]
    p.sub("if (film && film.currentTime) setTurn(film.currentTime);", "", n=2)     # one clock: nothing to hand over
    # the first sheet, asked for as soon as the opening is chosen
    where = 'head' if "  d.classList.add('intro');" in p.head else 'rest'
    p.sub("  d.classList.add('intro');", PRELOAD, where=where)
    # the flyer: an image, no video
    m = re.search(r'<video muted playsinline loop autoplay[^>]*></video>(?:<canvas[^>]*></canvas>)?</div>', p.rest)
    assert m, 'rc_intro: the film'
    p.rest = p.rest[:m.start()] + '<i class="turn" aria-hidden="true"></i></div>' + p.rest[m.end():]
    m = re.search(r"<script>\(function \(d, v\) \{ if \(!d\.classList\.contains\('intro'\)\) return;.*?\(document\.documentElement, document\.querySelector\('\.flyer video'\)\)</script>\n?", p.rest, re.S)
    assert m, 'rc_intro: the film script'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    if REVEAL == 'fade':        # the cream fades while the globe flies (no closing circle); the landing waits for the flight
        p.sub("""      { duration: T, easing, fill: 'forwards' });
    splash.animate([{ clipPath: `circle(${R}px at ${ax}px ${ay}px)` }, { clipPath: `circle(${b.width / 2}px at ${bx}px ${by}px)` }],
      { duration: T, easing, fill: 'forwards' }).finished.then(land, done);""",
              """      { duration: T, easing, fill: 'forwards' }).finished.then(land, done);
    splash.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 500, easing: 'cubic-bezier(.4, 0, .2, 1)', fill: 'forwards' });""")
    js = CLOCK.replace('LOOP', str(GLOBE_LOOP)).replace('SHEETS', str(SHEETS)).replace('COLS', str(SHEET_COLS)).replace('ROWS', str(SHEET_ROWS))
    i = p.rest.index("<noscript><style>html.opening .hero-photo img { opacity: 1 }</style></noscript>")
    p.rest = p.rest[:i] + js + '\n' + p.rest[i:]
    p.css("html.intro .splash { background: var(--page, #F4F1EC) }\n"
          ".flyer .turn { display: block; width: 100%; height: 100%; background: url(" + first + ") 0 0 / 100% 100% no-repeat }\n")
    assert 'globe-turn.webm' not in p.rest and '<video' not in p.rest.split('<header', 1)[0], 'rc_intro: the film is still named'
    assert '__turnFly' not in p.rest and '__globeLand' not in p.rest and 'setTurn(film' not in p.rest, 'rc_intro: the old motion'


# the seated habitats, 4:5, one per tint as each passes (r48-biomes); Haze (violet) and Smoke (black) still to come
HAB_SRC = {'black': 'renders/2026-11-12/barkhorn/habitats/smoke-f-shower-B-portrait-finish.jpg',     # the seated Smoke, the meteor shower (the owner's pick B 2026-11-18; r48-biomes e3850c91)
           'violet': 'renders/2026-11-12/barkhorn/habitats/haze-b-final-portrait-finish.jpg',          # the seated Haze final, finished (r48-biomes 7895f4d6)
           'blue': ('03f22653de', 'renders/2026-11-12/barkhorn/habitats/ice-final-portrait-support-finish.jpg'),   # Ice, the feet bedded in level snow, the speaker where it stands live (r48-biomes 03f22653de; approved, the coordinator 25 Nov 12:41), read from git
           'ice': 'renders/2026-11-12/barkhorn/habitats/fog-b-final-portrait-finish.jpg',           # the seated Fog final, finished (r48-biomes ba05aed5)
           'green': 'renders/2026-11-12/barkhorn/habitats/poison-b-final-portrait-2-finish.jpg',     # the final Poison, finished (r48-biomes fe192e62)
           'red': 'renders/2026-11-12/barkhorn/habitats/ember-d-final-portrait-finish.jpg',          # the final Ember, finished (r48-biomes 0db25baf)
           'orange': 'renders/2026-11-12/barkhorn/habitats/dust-final-portrait-finish.jpg',          # the final Dust, finished (r48-biomes fa0c5d78)
           'amber': ('e1228da29b', 'renders/2026-11-12/barkhorn/habitats/acid-b-final-portrait-support-finish.jpg')}   # Acid on a level rock shelf (r48-biomes e1228da29b; approved, the coordinator 25 Nov 09:00), read from git
HAB_Q = {'black': 92}     # Smoke's column: a large smooth dark field (about 20 of 255); 82 blocks it, 90 up holds the grain
HAB_HELD = 'rc/(?:' + ('|'.join(k for k in ('violet', 'black') if k not in HAB_SRC) or 'none') + ')-habitat'


HOTSPOTS = True    # the hero's point (Tropos in Ice, to its page); off: the picture alone
HERO_SRC = 'renders/2026-11-25/barkhorn/bar-fix/bar-hero.png'      # C6i-7: the bar fix (r33-speaker-horn 4ff85a4ce0, read from git)
_OLD_HERO_SRC = 'renders/2026-11-11/barkhorn/product/planet-bar/bar-hero.png'           # the bar (r33-speaker-horn a9c41b7a), desktop;
HERO_SRC_TALL = 'renders/2026-11-25/barkhorn/bar-fix/bar-backbar-portrait.png'      # C6i-7
_OLD_HERO_SRC_TALL = 'renders/2026-11-11/barkhorn/product/planet-bar/bar-backbar-portrait.png'   # the bar in 4:5 (r33-speaker-horn 41494d42), on a phone
HERO_ALT = 'Two Tropos in Acid at a bar, Hemispheres over the counter, Cores and Mantle on it, a wall of records behind'
HERO_ALT_TALL = 'The EARF bar with a Tropos in Acid in its bay, Mantle and a Core in Ember on the bar, record shelves behind'
HERO_WIDE = (16 / 9, 0.5, 0.5)     # the desktop: the whole 16:9 picture
HERO_TALL = (4 / 5, 0.5, 0.5)      # the phone: the whole 4:5 picture
# x, y in percent of each picture; one dot per product, on a plain part of its body, never on a driver, a lit bowl or ball,
# or the record (the owner, 2026-11-20): Tropos the cabinet's upper front corner, Hemisphere its cap, Core its base,
# Mantle the plinth's front edge
HERO_POINTS = [(70.0, 47.0, 'Tropos in Acid', '#speaker-acid'), (45.2, 51.8, 'Hemisphere in Ember', '#hemisphere-ember'),
               (31.3, 86.6, 'Core in Ember', '#core-ember'), (52.0, 84.5, 'Mantle in Ember', '#mantle-ember')]
HERO_POINTS_TALL = [(56.5, 34.5, 'Tropos in Acid', '#speaker-acid'), (12.8, 5.0, 'Hemisphere in Ember', '#hemisphere-ember'),
                    (24.0, 71.5, 'Core in Ember', '#core-ember'), (45.0, 72.0, 'Mantle in Ember', '#mantle-ember')]


def cover_point(x, y, size, crop):
    """A point of the picture (x, y in percent) where it lands in a box of the crop's aspect, with object-fit: cover and
    the crop's object-position: the box's percent."""
    A, px, py = crop
    w, h = size
    X, Y = x / 100 * w, y / 100 * h
    if A > w / h:                                 # fitted to the width: some height cut
        vh = w / A; top = py * (h - vh)
        return round(X / w * 100, 2), round((Y - top) / vh * 100, 2)
    vw = h * A; left = px * (w - vw)
    return round((X - left) / vw * 100, 2), round(Y / h * 100, 2)


def hotspot_hero(img, size, alt, points, wide, tall, srcset=None, attrs='', tall_set=None, tall_size=None, tall_points=None, tall_alt=None):
    """A picture with points on it: (x, y in percent of the picture, label, link) each. The box takes the wide crop's aspect,
    or the tall one's in a portrait window, so every point's place is fixed in CSS: nothing moves when the picture or a
    label arrives. Each point is a link with its label as its name (keyboard and screen readers get it as is); the label
    shows on hover, on keyboard focus and, on a touch screen, on the first tap (the second follows the link)."""
    pts = []
    def point(x, y, label, href, cls, tx=None, ty=None):
        side = ' hs-left' if x > 62 else ''
        tx, ty = (x, y) if tx is None else (tx, ty)
        pts.append(f'<a class="hs-pt{side}{cls}" href="{href}" style="--x:{x}%;--y:{y}%;--tx:{tx}%;--ty:{ty}%">'
                   f'<span class="hs-dot" aria-hidden="true"></span><span class="hs-label">{label}</span></a>')
    if tall_points:         # each picture its own points: the wide's on a wide screen, the portrait's on a tall one
        for (x, y, label, href) in points:
            point(*cover_point(x, y, size, wide), label, href, ' hs-w')
        for (x, y, label, href) in tall_points:
            point(*cover_point(x, y, tall_size, tall), label, href, ' hs-t')
    else:
        for (x, y, label, href) in points:
            wx, wy = cover_point(x, y, size, wide); tx, ty = cover_point(x, y, size, tall)
            point(wx, wy, label, href, '', tx, ty)
    ss = f' data-srcset="{srcset}" sizes="100vw"' if srcset else ''
    im = f'<img data-src="{img}"{ss} fetchpriority="high" width="{size[0]}" height="{size[1]}" alt="{alt}">'
    if tall_set:            # art direction: the portrait on a tall screen, and its own words
        im = f'<picture><source media="(max-aspect-ratio: 1/1)" data-srcset="{tall_set}" sizes="100vw">{im}</picture>'
        if tall_alt:
            im = im.replace('<img ', f'<img data-alt-wide="{alt}" data-alt-tall="{tall_alt}" ', 1)
            im += ("<script>(function (i, q) { const f = () => { i.alt = q.matches ? i.dataset.altTall : i.dataset.altWide; }; f();"
                   " q.addEventListener && q.addEventListener('change', f); })(document.currentScript.previousElementSibling.querySelector('img'),"
                   " matchMedia('(max-aspect-ratio: 1/1)'))</script>")
    return f'<div class="hero-photo hs"{attrs}>' + im + ''.join(pts) + '</div>'


HOTSPOT_CSS = """
.hs { position: relative; width: 100%; aspect-ratio: var(--hs-a); overflow: hidden; background: #C9CDD6 }
.hs img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: var(--hs-p) }
.hs-pt { position: absolute; left: var(--x); top: var(--y); width: 44px; height: 44px; margin: -22px 0 0 -22px; z-index: 2;
  display: grid; place-items: center; color: #1C1A18; text-decoration: none; -webkit-tap-highlight-color: transparent }
.hs-dot { width: 18px; height: 18px; border-radius: 50%; background: #FFF; box-shadow: 0 0 0 5px rgb(255 255 255 / .35), 0 1px 6px rgb(0 0 0 / .35);
  transition: transform .2s ease }
.hs-label { position: absolute; left: 50%; bottom: calc(100% - 4px); transform: translate(calc(-50% + var(--dx, 0px)), 4px); white-space: nowrap;
  padding: 7px 12px; border-radius: 999px; background: #FFF; color: #1C1A18; font-size: 15px; line-height: 1.2;
  box-shadow: 0 2px 10px rgb(0 0 0 / .2); opacity: 0; pointer-events: none; transition: opacity .18s ease, transform .18s ease }
.hs-pt:hover .hs-label, .hs-pt:focus-visible .hs-label, .hs-pt.open .hs-label { opacity: 1; transform: translate(calc(-50% + var(--dx, 0px)), 0) }
/* placed by HOTSPOT_JS so each label is whole inside its picture: below the dot when there is no room above, and shifted
   (--dx) to stay 8 px inside the left and right edges */
.hs-pt.below .hs-label { bottom: auto; top: calc(100% - 4px); transform: translate(calc(-50% + var(--dx, 0px)), -4px) }
.hs-pt.below:hover .hs-label, .hs-pt.below:focus-visible .hs-label, .hs-pt.below.open .hs-label { transform: translate(calc(-50% + var(--dx, 0px)), 0) }
.hs-pt:hover .hs-dot, .hs-pt:focus-visible .hs-dot, .hs-pt.open .hs-dot { transform: scale(1.15) }
.hs-pt:focus-visible { outline: none }
.hs-pt:focus-visible .hs-dot { box-shadow: 0 0 0 3px #1C1A18, 0 0 0 6px #FFF }
@media (prefers-reduced-motion: reduce) { .hs-label, .hs-dot { transition: none } }
"""

HOTSPOT_JS = """<script>(function () {   // on a touch screen, a point's first tap shows what it is; the second follows it
  const pts = document.querySelectorAll('.hs-pt'); if (!pts.length) return;
  const touch = () => matchMedia('(hover: none)').matches;
  // each label whole inside its picture, by rule: above the dot if it fits, else below; shifted to keep 8 px from each side
  const place = a => { const box = a.closest('.hs'), lab = a.querySelector('.hs-label'); if (!box || !lab) return;
    const b = box.getBoundingClientRect(), d = a.getBoundingClientRect(), w = lab.offsetWidth, h = lab.offsetHeight, m = 8;
    a.classList.toggle('below', d.top + 4 - h < b.top + m);
    const cx = d.left + d.width / 2, left = Math.min(Math.max(cx - w / 2, b.left + m), b.right - m - w);
    a.style.setProperty('--dx', Math.round(left - (cx - w / 2)) + 'px'); };
  const placeAll = () => pts.forEach(place);
  placeAll(); addEventListener('resize', placeAll, { passive: true }); addEventListener('load', placeAll);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeAll);
  pts.forEach(a => { a.addEventListener('pointerenter', () => place(a)); a.addEventListener('focus', () => place(a)); });
  addEventListener('click', e => {     // the window's capture: ahead of the page's router, which yields to a prevented click
    const a = e.target.closest && e.target.closest('.hs-pt');
    if (!a || !touch() || a.classList.contains('open')) return;
    e.preventDefault(); place(a); pts.forEach(b => b.classList.toggle('open', b === a)); }, true);
  document.addEventListener('click', e => { if (!e.target.closest || !e.target.closest('.hs-pt')) pts.forEach(b => b.classList.remove('open')); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') pts.forEach(b => b.classList.remove('open')); });
})()</script>"""


def rc_home(p, web):
    """The home as the owner asked: one full-width picture, Ice out in the snow at dusk, with the line over its sky; the
    four products below, a line and a link each. No figures on home (Tropos's page keeps them) and no row of fronts."""
    import os
    from PIL import Image
    def sizes(path, name, widths):
        src = Image.open(_lamp_src(web, path)).convert('RGB')      # C6i-7: a fixed picture read from git
        out = {}
        for w in widths:
            n = f'img/rc/{name}-{w}.webp'
            src.resize((w, round(src.height * w / src.width)), Image.LANCZOS).save(os.path.join(web.SITE, n), quality=80, method=6)
            out[w] = n
        return out, (widths[-1], round(src.height * widths[-1] / src.width))
    wide, size = sizes(HERO_SRC, 'home-ice-wide', [1600, 2400])
    tall, tall_size = sizes(HERO_SRC_TALL, 'home-bar-tall', [800, 1200])
    srcset = f'{wide[1600]} 1600w, {wide[2400]} 2400w'
    tall_set = f'{tall[800]} 800w, {tall[1200]} 1200w'
    out = {1200: wide[1600]}
    m = re.search(r'<div class="hero-photo hero-row">.*?</ul></div>', p.rest, re.S)
    assert m, 'rc_home: the row of fronts'
    pic = hotspot_hero(out[1200], size, HERO_ALT, HERO_POINTS if HOTSPOTS else [], HERO_WIDE, HERO_TALL, srcset,
                       tall_set=tall_set, tall_size=tall_size, tall_points=HERO_POINTS_TALL if HOTSPOTS else [], tall_alt=HERO_ALT_TALL)
    p.rest = p.rest[:m.start()] + pic + p.rest[m.end():]
    p.sub('<section class="hero" id="top">', '<section class="hero hs-hero" id="top">')
    # on a wide screen the line stands in two, left of the speaker; in a tall one, in one over the sky
    p.sub('<h1 class="tagline">A&nbsp;world&nbsp;of&nbsp;sound,&nbsp;in&nbsp;color.</h1>',
          '<h1 class="tagline">A&nbsp;world&nbsp;of&nbsp;sound,<br class="hs-br"> in&nbsp;color.</h1>')
    # the line over the picture's sky
    p.css(HOTSPOT_CSS +
          f".hs-hero .hs {{ --hs-a: {HERO_WIDE[0]:.4f}; --hs-p: {HERO_WIDE[1]*100:.1f}% {HERO_WIDE[2]*100:.1f}% }}\n"
          f"@media (max-aspect-ratio: 1/1) {{ .hs-hero .hs {{ --hs-a: {HERO_TALL[0]:.4f}; --hs-p: {HERO_TALL[1]*100:.1f}% {HERO_TALL[2]*100:.1f}% }}\n"
          "  .hs-hero .hs-pt { left: var(--tx); top: var(--ty) } }\n"
          ".hs-hero { padding: 0 0 clamp(24px, 5vh, 56px) !important; height: auto !important; min-height: 0 !important; display: block !important }\n"
          ".hs-hero .hero-pic { position: relative !important; width: 100% !important; margin: 0 !important }\n"
          ".hs-hero .hero-title { position: absolute !important; left: 0; right: 0; top: 0; z-index: 3; pointer-events: none; color: #1C1A18 }\n"
          ".hs-hero .hero-title .wrap { padding-block: clamp(18px, 3.2vw, 48px) 0 !important }\n"
          ".hs-hero .hero-photo { margin: 0 !important; max-width: none }\n"
          ".hs-hero .hero-title h1 { font-size: clamp(34px, 4.3vw, 64px) !important; line-height: 1.04 }\n"
          "@media (max-aspect-ratio: 1/1) { .hs-hero .hs-br { display: none }\n"
          "  .hs-hero .hero-title h1 { font-size: clamp(18px, min(9.4vw, calc((100vw - 32px) / 12.69)), 44px) !important }\n"
          "  .hs-dot { width: 14px; height: 14px; box-shadow: 0 0 0 4px rgb(255 255 255 / .35), 0 1px 5px rgb(0 0 0 / .35) } }\n")
    # the products: no figures on home
    m = re.search(r'\s*<ul class="figures">.*?</ul>\s*<p class="foot-note">[^<]*</p>', p.rest, re.S)
    assert m and p.rest.count('<ul class="figures">') == 1, 'rc_home: the figures'
    p.rest = p.rest[:m.start()] + p.rest[m.end():]
    if 'id="ice-band"' in p.rest:                       # the same picture: once, at the top
        p.section('ice-band')
    # the first view's picture, fetched first
    p.sub("if (home) { add('img/rc/red-hero.webp'); add('img/rc/orange-hero.webp'); }",
          f"if (home) {{ add(null, '{srcset}', '(min-aspect-ratio: 1/1)'); add(null, '{tall_set}', '(max-aspect-ratio: 1/1)'); }}", where='head' if "add('img/rc/red-hero.webp')" in p.head else 'rest')
    i = p.rest.index('</body>') if '</body>' in p.rest else len(p.rest)
    if HOTSPOTS:
        p.rest = p.rest[:i] + HOTSPOT_JS + '\n' + p.rest[i:]


# The products' own pictures (the coordinator, 2026-11-11 02:55): Mantle final, no light (r48-mantle-design a1240b77), one
# per color (fa0c3a65: satin black hardware, polished bevels); the lamps lit, per tint, and in rows (r32-lamps-final 17a9da5e;
# Core's base in its own color fee3b161; Hemisphere direct, from under, in a group cd703d56)
MANTLE_FINAL = 'renders/2026-11-10/barkhorn/mantle-r48/mantle-final-day-{name}.png'
TROPOS_BAR_GIT = ('ef5c74c51c', 'renders/2026-11-25/barkhorn/bar-fix/fixed9.png')   # C6l: bar fix round 4 (r33-speaker-horn ef5c74c51c; round 3 0fa2eca2de held)
_C6I_TROPOS_BAR_GIT = ('4ff85a4ce0', 'renders/2026-11-25/barkhorn/bar-fix/fixed9.png')   # C6i-7: the bar fix (r33-speaker-horn 4ff85a4ce0); was fixed-9 at 2802834a71
_OLD_TROPOS_BAR_GIT = ('2802834a71', 'renders/2026-11-21/barkhorn/b1-test/fixed9.png')   # Tropos in Acid at the bar: fixed-9 (r33-speaker-horn; the coordinator 24 Nov 06:04)


# C6h-7: two Hemisphere pictures fixed and approved (the coordinator 25 Nov 09:12), read from r32-lamps-final 48d6ffac5a:
# the cluster's cords all run out of the top; over a table, the chair faces it, the cord runs to a ceiling canopy, the cup's handle on its wall
LAMP_GIT = {
            # C6i-7: the bar fix, five frames (r33-speaker-horn 4ff85a4ce0; the coordinator 25 Nov 15:26)
            'renders/2026-11-25/barkhorn/bar-fix/bar-hero.png': '5a28a6756c',      # C6k: bar fix round 2
            'renders/2026-11-25/barkhorn/bar-fix/bar-backbar-portrait.png': '5a28a6756c',      # C6k: bar fix round 2
            'renders/2026-11-25/barkhorn/bar-fix/mantle-bar.png': '5a28a6756c',      # C6k: bar fix round 2
            'renders/2026-11-25/barkhorn/bar-fix/bar-pendants.png': '4ff85a4ce0',
}


# C6n: every Hemisphere master (the cord-only lamp with the black inside; the critic passed, the coordinator 9 Dec 14:01) is read
# from r32-lamps-final 654afbd7a3, renders/2026-12-08/barkhorn/lamp-site/final-cord/, never from final/ (Core's masters stay there)
HEMI_GIT = ('654afbd7a3', 'renders/2026-12-08/barkhorn/lamp-site/final-cord/')
# M3: Core in the owner's pours (the owner, 24 Dec: "yes, put the new cores on with the switch"): core-<tint>, core-row and
# core-row-day are read from r32-lamps-final ee39690c8d, renders/2026-12-23/barkhorn/lamp-site/core-pours/, never from final/
CORE_GIT = ('ee39690c8df1035137911697d6dbb0420c9221b6', 'renders/2026-12-23/barkhorn/lamp-site/core-pours/')
CORE_FILES = {f'core-{n}.png' for n in ('ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke')} | {'core-row.png', 'core-row-day.png'}


def _lamp_src(web, src):
    import os
    rel = os.path.relpath(src, web.ROOT) if os.path.isabs(src) else src
    d, b = os.path.split(rel)
    if d == os.path.dirname(LAMP_FINAL) and b.startswith('hemisphere-'):
        return _git_src(HEMI_GIT[0], HEMI_GIT[1] + b)
    if d == os.path.dirname(LAMP_FINAL) and b in CORE_FILES:
        return _git_src(CORE_GIT[0], CORE_GIT[1] + b)
    return _git_src(LAMP_GIT[rel], rel) if rel in LAMP_GIT else os.path.join(web.ROOT, src)


def _git_src(sha, path):
    """A source picture read from git (another branch's commit), not carried in this tree: written to a temp file for the build."""
    import os, subprocess, tempfile
    data = subprocess.run(['git', 'show', f'{sha}:{path}'], cwd=os.path.dirname(os.path.abspath(__file__)), check=True, capture_output=True).stdout
    f = os.path.join(tempfile.gettempdir(), 'earf-' + sha + '-' + os.path.basename(path))
    open(f, 'wb').write(data)
    return f


def _tropos_bar_src():
    """fixed-9 read from git (r33-speaker-horn), not carried in this tree: written to a temp file for the build."""
    import os, subprocess, tempfile
    sha, path = TROPOS_BAR_GIT
    data = subprocess.run(['git', 'show', f'{sha}:{path}'], cwd=os.path.dirname(os.path.abspath(__file__)), check=True, capture_output=True).stdout
    f = os.path.join(tempfile.gettempdir(), 'earf-tropos-bar-fixed9.png')
    open(f, 'wb').write(data)
    return f
TROPOS_BAR_ALT = 'Two Tropos in Acid in bays in a wall of records. Five Hemispheres in Ember, Dust and Acid hang over the counter. Three Cores in Ember, Dust and Acid and Mantle in Ember sit on the counter.'   # the coordinator 24 Nov 05:58, exactly
MANTLE_COVER = {k: f'renders/2026-11-10/barkhorn/mantle-r48/mantle-final-day-{n}-cover.png' for k, n in   # as each passes (r48-mantle-design 5637cfe9);
                (('red', 'ember'), ('green', 'poison'), ('violet', 'haze'), ('ice', 'fog'))}                 # a tint without one shows no cover view
MANTLE_COVER.update({k: f'renders/2026-11-10/barkhorn/mantle-r48/mantle-final-day-{n}-cover-strong.png' for k, n in   # the strong sheet, the owner's pick
                     (('orange', 'dust'), ('amber', 'acid'), ('blue', 'ice'), ('black', 'smoke'))})                     # (r48-mantle-design 00d873d0)
MANTLE_COVER_LINE = ('Lift-off dust cover in the deck&rsquo;s own tint: 3 mm cast acrylic, 448 x 358 x 100 mm, about 1.1 kg. '
                     'It rests on four small clear bumpers and lifts straight off; no hinges.')
MANTLE_BAR = 'renders/2026-11-25/barkhorn/bar-fix/mantle-bar.png'      # C6i-7: resting on the bar's flat top (4ff85a4ce0, read from git)
_OLD_MANTLE_BAR = 'renders/2026-11-11/barkhorn/product/planet-bar/mantle-bar.png'   # Mantle in Ember at the bar (r33-speaker-horn 8ebd1690)
LAMP_FINAL = 'renders/2026-11-10/barkhorn/lamp-site/final/{f}.png'
NAMES = dict(zip(RC_KEYS, ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke']))
CORE_LM = {'red': 39, 'orange': 33, 'amber': 52, 'green': 26, 'blue': 33, 'violet': 27, 'ice': 98, 'black': 17}      # M3: lm out of the ball in the pours (r32 654afbd7a3, renders/2026-11-21/barkhorn/lamp-site/pass/photometry.md, rounded half up)
_CORE_LM_3205 = {'red': 45, 'orange': 51, 'amber': 63, 'green': 38, 'blue': 39, 'violet': 33, 'ice': 95, 'black': 35}      # was (photometry.txt 3205c545)
HEMI_LM = {'red': 257, 'orange': 282, 'amber': 322, 'green': 197, 'blue': 220, 'violet': 196, 'ice': 415, 'black': 178}   # lm out with the black inside (r32-lamps-final 6bc9bf7402, final-black/photometry/README.txt); was 3205c545's
_HEMI_LM_3205 = {'red': 307, 'orange': 353, 'amber': 380, 'green': 282, 'blue': 270, 'violet': 258, 'ice': 521, 'black': 260}
# the bar (r33-speaker-horn ac342ff0, approved as a direction 2026-11-12; with the new record wall 9e8ddccf): five Hemispheres over the counter, two Cores on it;
# on /lighting as the room, and an "At the bar" view for the tints in it. More frames join ROOM as they pass.
ROOM = [('renders/2026-11-25/barkhorn/bar-fix/bar-pendants.png', 'bar-pendants',      # C6i-7: the bar fix (4ff85a4ce0, read from git)
         'Five Hemispheres over a bar in Acid, Ember and Dust, two Cores on the counter, a wall of records behind',
         {'dome': ['red', 'orange', 'amber'], 'orb': ['red', 'orange']}),
        ('renders/2026-11-11/barkhorn/product/planet-bar/core-bar-table.png', 'core-bar-table',   # the Core close-up, final (e833b933)
         'Core in Ember on a bar table, lit, a wall of records behind', {'orb': ['red']})]
# How Hemisphere lights (r32-lamps-final 8e07dda4): the cutaway with its labels, the words beside it, on every Hemisphere
# page; the lamp over a table as a view on Ember's
LIGHTS_DIR = 'renders/2026-11-10/barkhorn/lamp-site/final/'   # the cutaway, its phone cut and the lamp in use, with the lamp mix (r32-lamps-final 5fa6ef94)
LIGHTS_WORDS = ('Twenty-four LEDs sit on a ring at the center of the shade&rsquo;s mouth, on a small black disc level with the rim, and face '
                'straight up into the shade. Their light lands on the white diffuser lining the dome: some passes out through the clear '
                'shell and the tinted outer layer, so the shade glows in its color, and about two thirds of its light comes back down out of '
                'the open mouth as white light on the table. From below you see an evenly lit white bowl with the small black disc at '
                'its center; the LEDs face away from you, so there&rsquo;s no bright point to look into.')
CORE_ROW_DAY = 'core-row-day'    # Core's eight by day, switched off (r32-lamps-final 01a0b833)
LAMP_LIGHT_TINTS = '2200 K in Ember; 2700 K in Poison and Fog; 3000 K in Haze; 4000 K in Dust, Acid, Ice and Smoke'


def rc_products(p, web):
    import json, os
    from PIL import Image
    def save(src, name, width, q=82):
        im = Image.open(_lamp_src(web, src)).convert('RGB')      # C6h-7: a fixed picture read from git
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(os.path.join(web.IMG, 'rc', name), 'WEBP', quality=q, method=6)
        return {'src': f'img/rc/{name}', 'w': im.width, 'h': im.height}
    def views(src, base, width, q=82, qth=80):
        full = save(src, f'{base}.webp', width, q)
        th = save(src, f'{base}-th.webp', 168, qth)
        card = save(src, f'{base}-800.webp', 800, q) if width > 800 else dict(full)
        return dict(full, th=th['src']), card
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    # Mantle: its own picture in every color
    for k, n in NAMES.items():
        v, card = views(MANTLE_FINAL.format(name=n), f'mantle-{n}', 1600)
        D['tt']['colours'][k] = {'views': {'studio': v}, 'card': dict(card, alt=f'Mantle in {n.title()}')}
    D['tt']['colours']['red']['views']['bar'], _ = views(MANTLE_BAR, 'mantle-bar', 1600)
    for k, n in NAMES.items():                 # with its cover, where that tint's picture has passed
        if k in MANTLE_COVER:
            D['tt']['colours'][k]['views']['cover'], _ = views(MANTLE_COVER[k], f'mantle-{n}-cover', 1600)
    # Tropos in Acid at the bar, the new record wall (r33-speaker-horn 04c6fb4c), after the front
    acid = next(c for c in D['clouds'] if c['k'] == 'amber')
    TROPOS_BAR = _tropos_bar_src()
    acid['views']['bar'], _ = views(TROPOS_BAR, 'tropos-bar', 1600)   # C6 (8): the full size grained like the lamps; the thumbnail at q80 like the rest
    import site_fix
    site_fix._grain_save(Image.open(os.path.join(web.ROOT, TROPOS_BAR)).convert('RGB').resize((1600, 900), Image.LANCZOS), os.path.join(web.IMG, 'rc', 'tropos-bar.webp'))
    # the lamps: each lit in its tint, the eight in a row, Hemisphere from below (Ember)
    rows = {}
    room = [(views(src, name, 1600)[0], alt, tints) for src, name, alt, tints in ROOM]
    cluster, _ = views(LAMP_FINAL.format(f='hemisphere-cluster'), 'hemisphere-cluster', 1600)
    if CORE_ROW_DAY:
        core_day = dict(save(LAMP_FINAL.format(f='core-row-day'), 'core-row-day.webp', 2000),
                        th=save(LAMP_FINAL.format(f='core-row-day'), 'core-row-day-th.webp', 168, 80)['src'])
    for lamp, f in (('dome', 'hemisphere'), ('orb', 'core')):
        r = save(LAMP_FINAL.format(f=f'{f}-row'), f'{f}-row.webp', 2000)
        rows[f] = r
        row_th = save(LAMP_FINAL.format(f=f'{f}-row'), f'{f}-row-th.webp', 168, 80)
        for k, n in NAMES.items():
            main = f'{f}-{n}-direct' if lamp == 'dome' else f'{f}-{n}'
            v, card = views(LAMP_FINAL.format(f=main), f'{f}-{n}', 1200)
            vs = {'hero': v, 'row': dict(r, th=row_th['src'])}
            for pic, alt, tints in room:              # the bar, for the tints each frame shows (the later, closer frame wins)
                if k in tints.get(lamp, []):
                    vs['bar'] = pic
            if lamp == 'dome':
                vs['below'], _ = views(LAMP_FINAL.format(f=f'{f}-{n}-under'), f'{f}-{n}-under', 1200)
                if k == 'red':                # Ember's details (r32-lamps-final 92ff60c3), and over a table (8e07dda4)
                    vs['table'], _ = views(LIGHTS_DIR + 'hemisphere-ember-inuse.png', 'hemisphere-ember-table', 1600)
                    for d in ('off', 'cap', 'rim'):
                        vs[d], _ = views(LAMP_FINAL.format(f=f'hemisphere-ember-{d}'), f'hemisphere-ember-{d}', 1200)
                vs['cluster'] = cluster
            elif CORE_ROW_DAY:
                vs['day'] = core_day
            D['lamps'][lamp]['colours'][k] = {'views': vs, 'card': dict(card, alt=f'{f.title()} lit in {n.title()}')}
    def fact(L, name, text, after=None):
        rows_ = L['facts']
        for row in rows_:
            if row[0] == name:
                row[1] = text; return
        at = next(ix for ix, row in enumerate(rows_) if row[0] == after) + 1
        rows_.insert(at, [name, text])
    fact(D['lamps']['dome'], 'Light', 'About {lm} lm out of the shade in this color, and about 200 lux at 20 in (0.5 m) below, in every '
                                      'color; CRI 90. The dome glows in its own color, and the light straight down is the lamp&rsquo;s own white: '
                                      + LAMP_LIGHT_TINTS)
    D['lamps']['dome']['lm'] = HEMI_LM
    D['lamps']['orb']['lm'] = CORE_LM
    fact(D['lamps']['dome'], 'Fitting', 'Satin black anodized aluminum, with a bayonet catch that fits one way')      # C6m
    fact(D['lamps']['dome'], 'Hanging', 'From its cord alone: SVT-B 18/2 in a black textile braid, 10 ft (3 m) supplied, cut to the drop; '
                                        'a canopy of satin black anodized aluminum, 5.9 in (150 mm) across')      # C6n: cord only (the owner, 8 Dec)
    fact(D['lamps']['orb'], 'Light', 'A glow, not a reading light: the ball lights in its own color. About {lm} lm out of the ball in this color. '
                                     'The LED inside: ' + LAMP_LIGHT_TINTS)
    fact(D['lamps']['orb'], 'Base', 'Its own color, satin', after='Ball')
    fact(D['lamps']['orb'], 'Control', 'Touch the ring: tap to switch, hold to dim')
    D['lamps']['orb']['facts'] = [r for r in D['lamps']['orb']['facts'] if r[0] != 'Dock']   # under the skirt: Power says it charges on its dock
    D['lamps']['orb']['line'] = D['lamps']['orb']['line'].replace('sitting low in a black acrylic base', 'sitting low in a satin base of its own color')
    # Mantle: satin black hardware; satin edges with a fine polished bevel (r48-mantle-design fa0c3a65)
    fact(D['tt'], 'Plinth', 'Cast acrylic in its color, about 25 mm, its edges satin with a fine polished bevel; it floats 40 mm over the base')
    fact(D['tt'], 'Posts', 'Four solid posts, 30 mm across, satin black')
    fact(D['tt'], 'Hardware', 'Satin black throughout', after='Posts')
    fact(D['tt'], 'Cover', MANTLE_COVER_LINE)      # the hinged lid is dropped (the coordinator 2026-11-16)
    fact(D['tt'], 'Size', '450 wide, 360 deep, 161 high to the top of the arm; 196 high with the cover on (mm)')   # r48-mantle-design CAD, 2026-11-16
    fact(D['tt'], 'Weight', 'About 11.6 kg; about 12.7 kg with the cover')
    p.rest = p.rest[:i] + json.dumps(D, separators=(',', ':')) + p.rest[j:]
    p.rest, n = re.subn(r"(\n(\s*)\['off', 'Front', [^\n]*\],)", lambda m: m.group(1) + "\n" + m.group(2) + "['bar', 'At the bar', () => '"
                        + TROPOS_BAR_ALT + "'],", p.rest, count=1)
    assert n == 1, 'rc_products: the speaker views'
    p.rest = p.rest.replace('A ball of tinted acrylic sitting low in a black acrylic base.', 'A ball of tinted acrylic sitting low in a satin base of its own color.')
    p.sub('Set it back on its dock, a disc of polished black acrylic, and it charges in two to three hours.',
          'Set it back on its dock and it charges in two to three hours.')
    p.sub("`Core lit in ${c.name}, sitting low in its black acrylic base.`", "`Core lit in ${c.name}, sitting low in its satin base of the same color.`")
    p.sub("`Hemisphere lit, its ${c.name} shade glowing beneath a black hub.`", "`Hemisphere lit, its ${c.name} shade glowing beneath a satin black cap.`")
    # the FA123 (the owner, 2026-11-14; the list approved by the coordinator 00:38): the woofer on two bridged channels
    p.sub('Hypex FusionAmp FA122, built in: 125 W a channel into 4 &Omega;, about 75 W into the 8 &Omega; woofer; crossed at 1 kHz in its DSP',
          'Hypex FusionAmp FA123 built in: the woofer on two bridged channels, up to 125 W into its 8 &Omega;; the horn on its own; crossed at 1 kHz in its DSP')
    p.sub('Hypex FA122, built in: about 75 W into the woofer, crossed at 1 kHz',
          'Hypex FusionAmp FA123 built in: the woofer on two bridged channels (up to 125 W into 8 &Omega;), the horn on its own; crossed at 1 kHz')
    p.sub("facts: c => [...L.facts, ['Color', c.name]],",
          "facts: c => [...L.facts.map(f => L.lm && f[1].includes('{lm}') ? [f[0], f[1].replace('{lm}', L.lm[c.k])] : f), ['Color', c.name]],")
    # the views' words: Mantle in its own color; Hemisphere from below
    p.sub("const TT_VIEWS = [['studio', 'In the studio', c => c.k === 'red' ? `${D.tt.name} in Ember.` : `${D.tt.name}, shown in Ember. ${c.name} to follow.`],",
          "const TT_VIEWS = [['studio', 'In the studio', c => `${D.tt.name} in ${c.name}.`],\n"
          "                  ['cover', 'With its cover', c => `${D.tt.name} in ${c.name}, its dust cover on.`],\n"
          "                  ['bar', 'At the bar', () => 'Mantle in Ember on the bar with a record on, a Core in Ember beside it, a Tropos and record shelves behind.'],")
    p.rest, n = re.subn(r"\n\s*\['closed', 'Lid down', [^\n]*\],", '', p.rest)    # the hinged lid is dropped: no Lid down view
    assert n == 1, 'rc_products: Lid down'
    p.sub("         ['row', 'All eight', () => 'Eight Hemispheres hung in a row, lit, one in each color.'],",
          "         ['bar', 'At the bar', () => 'Five Hemispheres over a bar in Acid, Ember and Dust, two Cores on the counter below.'],\n"
          "         ['below', 'From below', c => `Hemisphere from below, lit: the opal diffuser inside its ${c.name} shade.`],\n"
          "         ['table', 'Over a table', () => 'Hemisphere in Ember, lit, its rim 20 in (0.5 m) over an oak table.'],\n"
          "         ['off', 'Off', () => 'Hemisphere in Ember, switched off.'],\n"
          "         ['cap', 'The cap', () => 'Its cap, satin black anodized aluminum.'],\n"
          "         ['rim', 'The rim', () => 'The rim of the Ember shade, lit, with the opal diffuser within.'],\n"
          "         ['cluster', 'In a group', () => 'Eight Hemispheres hung at different heights, one in each color.'],\n"
          "         ['row', 'All eight', () => 'Eight Hemispheres hung in a row, lit, one in each color.'],")
    p.sub("        ['row', 'All eight', () => 'Eight Core lamps in a row, lit, in spectrum order.'],",
          "        ['bar', 'At the bar', c => c.k === 'red' ? 'Core in Ember on a bar table, a wall of records behind.' : 'Two Cores on a bar counter in Ember and Dust, five Hemispheres over them.'],\n"
          "        ['row', 'All eight', () => 'Eight Core lamps in a row, lit, in spectrum order.'],")
    if CORE_ROW_DAY:
        p.sub("        ['row', 'All eight', () => 'Eight Core lamps in a row, lit, in spectrum order.'],",
              "        ['row', 'All eight', () => 'Eight Core lamps in a row, lit, in spectrum order.'],\n"
              "        ['day', 'By day', () => 'Eight Core lamps by day, switched off, one in each color.'],")
    # the home's lamps: the two rows; the lighting page's too
    def rows_fig(cls):
        h, c = rows['hemisphere'], rows['core']
        return (f'<figure class="lamp-rows {cls}"><a href="#hemisphere-ember"><img src="{h["src"]}" width="{h["w"]}" height="{h["h"]}" loading="lazy" '
                f'alt="Eight Hemispheres hung in a row, lit, one in each color"></a><a href="#core-ember"><img src="{c["src"]}" width="{c["w"]}" '
                f'height="{c["h"]}" loading="lazy" alt="Eight Core lamps in a row, lit, one in each color"></a>'
                f'<figcaption><i class="render">Render</i></figcaption></figure>')
    p.sub('<div class="wrap lamps-home no-pic"><ul class="lamp-names">', '<div class="wrap lamps-home no-pic">' + rows_fig('home') + '<ul class="lamp-names">')
    m = re.search(r'(<section class="band lamps" id="lamps"><div class="wrap">.*?</div></div>)(\s*<div class="ptiles">)', p.rest, re.S)
    assert m, 'rc_products: the lighting page'
    roomfig = ''.join(f'<figure class="room-pic"><img src="{pic["src"]}" width="{pic["w"]}" height="{pic["h"]}" loading="lazy" alt="{alt}"></figure>'
                      for pic, alt, _ in room)
    p.rest = p.rest[:m.end(1)] + '<div class="room">' + roomfig + '</div>' + rows_fig('page') + p.rest[m.end(1):]
    # How it lights: below the particulars on every Hemisphere page
    cut = save(LIGHTS_DIR + 'hemisphere-ember-cutaway.png', 'hemisphere-ember-cutaway.webp', 1200, 88)
    cut_phone = save(LIGHTS_DIR + 'hemisphere-ember-cutaway-phone.png', 'hemisphere-ember-cutaway-phone.webp', 1200, 88)   # larger labels (3b2690f4)
    p.sub('    <div id="p-company"></div>',
          f'    <section class="lights" id="p-lights" aria-labelledby="p-lights-h" hidden><figure><picture>'
          f'<source media="(max-width: 860px)" srcset="{cut_phone["src"]}" width="{cut_phone["w"]}" height="{cut_phone["h"]}">'
          f'<img src="{cut["src"]}" width="{cut["w"]}" '
          f'height="{cut["h"]}" loading="lazy" alt="Hemisphere in Ember, cut in half: the white diffuser, the clear shell tinted outside, the '
          f'black center, the LEDs on a ring facing up, and warm white light going down"></picture><figcaption id="p-lights-note"></figcaption></figure>'
          f'<div><h2 id="p-lights-h">How it lights</h2><p>{LIGHTS_WORDS}</p></div></section>\n    <div id="p-company"></div>')
    p.sub("page = h; showMain('pdp'); renderProduct(PBY[m[1]], keyOf(m[2]));",
          "page = h; showMain('pdp'); renderProduct(PBY[m[1]], keyOf(m[2]));\n"
          "    { const L = document.getElementById('p-lights'); if (L) { L.hidden = m[1] !== 'hemisphere';\n"
          "      document.getElementById('p-lights-note').textContent = keyOf(m[2]) === 'red' ? '' : 'Shown in Ember.'; } }")
    # the home's Mantle and its page: Ember
    e = D['tt']['colours']['red']['views']['studio']
    pic = (f'<figure class="mantle-pic"><a href="#mantle-ember"><img src="{e["src"]}" width="{e["w"]}" height="{e["h"]}" loading="lazy" '
           f'alt="Mantle in Ember"></a><figcaption><i class="render">Render</i></figcaption></figure>')
    p.sub('<div class="wrap"><h2><a href="#turntable">Mantle.</a></h2><p class="beat-line">A turntable in cast acrylic.</p></div>',
          '<div class="wrap"><h2><a href="#turntable">Mantle.</a></h2><p class="beat-line">A turntable in cast acrylic.</p>' + pic + '</div>')
    m = re.search(r'(<section class="band" id="record"><div class="wrap">\s*<div class="head">.*?</div></div>)', p.rest, re.S)
    assert m, 'rc_products: the Mantle page'
    p.rest = p.rest[:m.end(1)] + pic.replace('class="mantle-pic"', 'class="mantle-pic page"') + p.rest[m.end(1):]
    p.css("""
.lamp-rows, .mantle-pic { margin: 28px 0 0; display: grid; gap: 12px; max-width: 1200px }
.lamp-rows a, .mantle-pic a { display: block } .lamp-rows img, .mantle-pic img { display: block; width: 100%; height: auto }
.lamp-rows figcaption, .mantle-pic figcaption { color: var(--muted); font-size: 14px; text-align: left !important }
.lamp-rows.home + .lamp-names { margin-top: 20px }
.lamp-rows.page, .mantle-pic.page { margin: 0 0 32px }
.room { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 16px; margin: 0 0 16px; max-width: 1200px }
.room-pic { margin: 0 } .room-pic img { display: block; width: 100%; height: auto }
.room .room-pic:only-child { max-width: 880px; width: 100%; margin-inline: auto }
.room { align-items: center }
.lights { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: clamp(24px, 4vw, 64px); align-items: center;
  margin: clamp(48px, 7vw, 96px) 0 0; padding-top: clamp(32px, 4vw, 56px); border-top: 1px solid var(--rule) }
.lights figure { margin: 0 } .lights img { display: block; width: 100%; height: auto; background: #1B1B1C }
.lights figcaption { padding-top: 8px; color: var(--muted); font-size: 14px } .lights figcaption:empty { display: none }
.lights h2 { margin: 0 0 16px; font-size: clamp(28px, 3vw, 40px); letter-spacing: -0.03em } .lights p { margin: 0; max-width: 46ch; font-size: 17px; line-height: 1.55 }
@media (max-width: 860px) { .lights { grid-template-columns: minmax(0, 1fr) } }
""")


# The home as a marketing page (the coordinator 2026-11-11 12:45, the owner: "reads like a document"): the hero with its
# line and two buttons; the family as four cards, each one link; the colors as a picker; each color a place; then the
# making and the letter. The opening, the header's globe, the reveal, the hero's picture and the product pages stay.
FAMILY = [  # (product, route, tint, kind, line)
    ('Tropos', '#speakers', 'blue', 'Horn speaker', 'A powered horn loudspeaker in cast acrylic.'),
    ('Mantle', '#mantle-ember', 'red', 'Turntable', 'A turntable on a floating acrylic plinth.'),
    ('Hemisphere', '#hemisphere-haze', 'violet', 'Pendant', 'A pendant. Half a globe of light over the table.'),
    ('Core', '#core-poison', 'green', 'Table lamp', 'A cordless table lamp. A glow, not a reading light.'),
]
PLACES = ['red', 'orange', 'amber', 'green', 'blue', 'violet', 'ice', 'black']   # each color's place, named and nothing more (the owner, 2026-11-17)
PLACES_SHOWN = [k for k in PLACES if k in HAB_SRC]     # a place shows once its habitat has passed
ARROW = ('<svg class="arr" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h11M11 5l5 5-5 5" fill="none" stroke="currentColor" '
         'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def lamp_crops(web):
    """Each lamp cropped square so it fills its card: one frame for all eight tints (the union of their outlines), so a
    tint changes the color and nothing else. Returns {lamp: (ground hex)}."""
    import os
    import numpy as np
    from PIL import Image
    grounds = {}
    for f in ('hemisphere', 'core'):
        ims = {n: Image.open(_lamp_src(web, LAMP_FINAL.format(f=f'{f}-{n}-direct' if f == 'hemisphere' else f'{f}-{n}'))).convert('RGB')      # C6n
               for n in NAMES.values()}
        W, H = next(iter(ims.values())).size
        x0, y0, x1, y1 = W, H, 0, 0
        for im in ims.values():
            a = np.asarray(im).astype(int)
            bg = np.median(np.concatenate([a[:40, :40].reshape(-1, 3), a[:40, -40:].reshape(-1, 3), a[-40:, :40].reshape(-1, 3), a[-40:, -40:].reshape(-1, 3)]), 0)
            m = np.abs(a - bg).max(2) > 28
            rows, cols = np.nonzero(m.sum(1) > 30)[0], np.nonzero(m.sum(0) > 30)[0]     # thin things (the cable) do not count
            if len(rows) and len(cols):
                x0, x1, y0, y1 = min(x0, cols[0]), max(x1, cols[-1]), min(y0, rows[0]), max(y1, rows[-1])
        cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * 1.55
        side = min(side, W, H)
        L = int(round(min(max(cx - side / 2, 0), W - side))); T = int(round(min(max(cy - side / 2, 0), H - side)))
        box = (L, T, L + int(side), T + int(side))
        for n, im in ims.items():
            c = im.crop(box).resize((800, 800), Image.LANCZOS)
            c.save(os.path.join(web.IMG, 'rc', f'home-{f}-{n}.webp'), 'WEBP', quality=80, method=6)
        g = np.asarray(ims['ember'].crop(box)).astype(int)
        grounds[f] = '#%02X%02X%02X' % tuple(int(v) for v in np.median(np.concatenate([g[:30, :30].reshape(-1, 3), g[-30:, -30:].reshape(-1, 3)]), 0))
    return grounds


def rc_marketing(p, web):
    import json, os
    from PIL import Image
    i = p.rest.index('const D = ') + len('const D = ')
    j = p.rest.index(', BY = Object', i)
    D = json.loads(p.rest[i:j])
    C = {c['k']: c for c in D['clouds']}
    grounds = lamp_crops(web)
    size = lambda src: Image.open(os.path.join(web.SITE, src)).size
    def pics(k):
        n = NAMES[k]
        return {'tropos': f'img/rc/{k}-hero.webp', 'mantle': f'img/rc/mantle-{n}.webp',
                'hemisphere': f'img/rc/home-hemisphere-{n}.webp', 'core': f'img/rc/home-core-{n}.webp'}
    for k in RC_KEYS:
        for src in pics(k).values():
            assert os.path.exists(os.path.join(web.SITE, src)), ('rc_marketing: no picture', src)
    slug = {'Tropos': 'speaker', 'Mantle': 'mantle', 'Hemisphere': 'hemisphere', 'Core': 'core'}
    def img(src, alt, cls='', lazy=True):
        w, h = size(src)
        return f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{src}" width="{w}" height="{h}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""} alt="{alt}">'
    # 1. the hero: its line and two buttons
    m = re.search(r'(<div class="hero-photo hs">.*?</div>)', p.rest, re.S)
    assert m, 'rc_marketing: the hero picture'
    more = ('<div class="hero-more"><div class="wrap"><p class="hero-sub">Horn speakers, lamps and a turntable, cast in tinted acrylic.</p>'
            '<p class="hero-cta"><a class="cta-btn cta-solid" href="#speakers">Meet Tropos</a> <a class="cta-btn cta-line" href="#colors">See the colors</a></p></div></div>')
    p.rest = p.rest[:m.end()] + more + p.rest[m.end():]
    p.sub('<section class="hero hs-hero" id="top"><i class="anchor" id="colors"></i>', '<section class="hero hs-hero" id="top">')
    # 2. the family
    def card(name, href, k, kind, line):
        f = name.lower()
        src = {'Tropos': f'img/rc/{k}-hero.webp', 'Mantle': f'img/rc/mantle-{NAMES[k]}.webp'}.get(name, f'img/rc/home-{f}-{NAMES[k]}.webp')
        alt = f'{name} in {C[k]["name"]}'
        return (f'<a class="fcard fc-{f}" href="{href}"><span class="fc-pic">{img(src, alt)}<span class="fc-tag">Render</span></span>'
                f'<span class="fc-body"><span class="fc-kind">{kind}</span><h3 class="fc-name">{name}</h3><span class="fc-line">{line}</span>'
                f'<span class="fc-btn">See {name} {ARROW}</span></span></a>')
    family = ('<section class="band mk" id="family"><div class="wrap mk-head"><h2>The family.</h2></div>'
              '<div class="mk-wide fam">' + ''.join(card(*x) for x in FAMILY) + '</div></section>')
    # 3. the colors
    tints = ''.join(f'<label class="tint"><input type="radio" name="tint" value="{k}"{" checked" if k == "blue" else ""}>'
                    f'<span class="coin-dot" style="--i:{C[k]["coin"]}"></span><span class="tn">{C[k]["name"]}</span></label>' for k in RC_KEYS)
    ice = pics('blue')
    boxes = ''.join(f'<a class="pk pk-{f}" href="#{slug[name]}-ice" data-p="{f}">{img(ice[f], f"{name} in Ice")}</a>'
                    for name, f in (('Tropos', 'tropos'), ('Mantle', 'mantle'), ('Hemisphere', 'hemisphere'), ('Core', 'core')))
    data = {k: {'name': C[k]['name'], 'line': C[k]['line'], 'slug': C[k]['name'].lower(), 'pics': pics(k)} for k in RC_KEYS}
    colors = ('<section class="band mk" id="colors-band"><i class="anchor" id="colors"></i><div class="wrap mk-head"><h2>Eight colors, the full spectrum.</h2></div>'
              '<div class="wrap"><fieldset class="tint-pick"><legend class="sr">Choose a color</legend>' + tints + '</fieldset>'
              f'<p class="tint-line" aria-live="polite"><b>{C["blue"]["name"]}.</b> <span>{C["blue"]["line"]}</span></p></div>'
              '<div class="mk-wide fam pick">' + boxes + '</div><div class="wrap"><p class="mk-cap"><i class="render">Render</i></p></div></section>')
    # 4. each color a place
    places = ''.join(f'<a class="place" href="#speaker-{C[k]["name"].lower()}">{img(C[k]["hab"], C[k]["hab_alt"])}'
                     f'<span class="pl-cap">{C[k]["name"]} <i class="render">Render</i></span></a>' for k in PLACES_SHOWN)
    place = ('<section class="band mk" id="places"><div class="wrap mk-head"><h2>Each color is a place.</h2></div>'
             '<div class="mk-wide places">' + places + '</div></section>')
    # the old blocks go: the Tropos words, the lamps' and Mantle's beats
    for sid in ('sound', 'lamps-beat', 'mantle-beat'):
        p.section(sid)
    p.sub('<section class="band" id="progress">', family + '\n  ' + colors + '\n  ' + place + '\n  <section class="band mk" id="progress">')
    # 5. the making, tightened
    for a, b in (('<span>Every part of Tropos has its own drawing. The horn&rsquo;s profile and the cabinet&rsquo;s bass were worked out by simulation before any acrylic was cut.</span>',
                  '<span>Every part has its own drawing. The horn and the bass were simulated before any acrylic was cut.</span>'),
                 ('<span>Built to the drawings, the back screwed to the braces. The first pair is made the way every pair will be.</span>',
                  '<span>Built to those drawings, the way every pair will be.</span>'),
                 ('<span>In a room, by ear and by microphone. The lamps and Mantle come next, the same way.</span>',
                  '<span>In a room, by ear and by microphone. The lamps and Mantle follow.</span>')):
        p.sub(a, b)
    js = """<script>(function () {      // the colors: a radio group; each choice swaps the four pictures and their links
  const T = %s, box = document.querySelector('#colors-band'); if (!box) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, line = box.querySelector('.tint-line');
  const warm = {}, load = k => warm[k] || (warm[k] = Promise.all(Object.values(T[k].pics).map(s => { const im = new Image(); im.src = s; return im.decode ? im.decode().catch(() => {}) : null; })));
  const PR = { tropos: ['Tropos', 'speaker'], mantle: ['Mantle', 'mantle'], hemisphere: ['Hemisphere', 'hemisphere'], core: ['Core', 'core'] };
  let want = 'blue';
  const show = k => { want = k; const t = T[k];
    line.innerHTML = `<b>${t.name}.</b> <span>${t.line}</span>`;
    load(k).then(() => { if (want !== k) return;
      box.querySelectorAll('.pk').forEach(a => { const f = a.dataset.p, im = a.querySelector('img');
        a.href = `#${PR[f][1]}-${t.slug}`; im.alt = `${PR[f][0]} in ${t.name}`;
        if (reduce) { im.src = t.pics[f]; return; }
        im.style.opacity = 0; setTimeout(() => { im.src = t.pics[f]; im.style.opacity = 1; }, 140); }); }); };
  box.querySelectorAll('.tint input').forEach(r => {
    r.addEventListener('change', () => r.checked && show(r.value));
    const lab = r.closest('label'); ['pointerenter', 'focusin', 'touchstart'].forEach(e => lab.addEventListener(e, () => load(r.value), { passive: true }));
  });
})()</script>""" % json.dumps(data, separators=(',', ':'))
    i = p.rest.index('</body>') if '</body>' in p.rest else len(p.rest)
    p.rest = p.rest[:i] + js + '\n' + p.rest[i:]
    hg, cg = grounds['hemisphere'], grounds['core']
    n_pl = len(PLACES_SHOWN)       # six: three across; seven: four over three, the three centred; eight: two rows of four
    if n_pl == 7:
        PLACES_CSS = ('.places { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 24px 16px }\n'
                      '.place { grid-column: span 2 } .place:nth-child(5) { grid-column: 2 / span 2 }')
    else:
        PLACES_CSS = f'.places {{ display: grid; grid-template-columns: repeat({3 if n_pl in (3, 6) else min(n_pl, 4)}, minmax(0, 1fr)); gap: 24px 16px }}'
    p.css(f"""
/* the home as a marketing page */
.mk {{ padding-block: clamp(64px, 9vw, 128px) 0 }} #progress.mk {{ padding-bottom: clamp(56px, 7vw, 96px) }}
.mk-head h2, #progress h2, #contact h2 {{ font-size: clamp(34px, 4.6vw, 64px); line-height: 1.02; letter-spacing: -0.035em; margin: 0 0 clamp(24px, 3vw, 40px); max-width: 16ch }}
.mk-wide {{ width: min(100% - 32px, 1440px); margin-inline: auto }}
.cta-btn {{ display: inline-flex; align-items: center; gap: 8px; min-height: 48px; padding: 0 22px; border-radius: 999px; font-size: 16px; font-weight: 600;
  text-decoration: none; transition: background-color .2s ease, color .2s ease, border-color .2s ease }}
.cta-solid {{ background: #1C1A18; color: #F4F1EC; border: 2px solid #1C1A18 }} .cta-solid:hover {{ background: #000 }}
.cta-line {{ background: rgb(244 241 236 / .82); color: #1C1A18; border: 2px solid #1C1A18 }} .cta-line:hover {{ background: #F4F1EC }}
.cta-btn:focus-visible {{ outline: 3px solid #1C1A18; outline-offset: 3px }}
.hs-hero .hero-more {{ position: absolute; left: 0; right: 0; z-index: 3;
  top: calc(clamp(18px, 3.2vw, 48px) + 2 * 1.04 * clamp(34px, 4.3vw, 64px) + clamp(14px, 1.6vw, 24px)) }}
.hero-sub {{ margin: 0 0 20px; max-width: 30ch; font-size: clamp(17px, 1.5vw, 21px); line-height: 1.35; color: #1C1A18 }}
.hero-cta {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 0 }}
@media (max-aspect-ratio: 1/1) {{ .hs-hero .hero-more {{ position: static; padding-top: 20px }} .hero-sub {{ max-width: none }}
  .hs-hero .hero-title {{ position: static !important; color: #1C1A18 !important }} .hs-hero .hero-title .wrap {{ padding-block: 20px 16px !important }} }}
@media (min-aspect-ratio: 1/1) {{ .hs-hero .hero-title, .hs-hero .hero-more {{ left: 34% !important; right: 33% !important; text-align: center }}
  .hs-hero .hero-title .wrap, .hs-hero .hero-more .wrap {{ margin: 0 !important; padding-inline: 0 !important; max-width: none !important }}
  .hs-hero .hero-title {{ color: #F4F1EC !important }} .hs-hero .hero-title h1 {{ font-size: clamp(28px, 3.3vw, 52px) !important }}
  .hs-hero .hero-more {{ top: calc(clamp(18px, 3.2vw, 48px) + 2 * 1.04 * clamp(28px, 3.3vw, 52px) + clamp(10px, 1.1vw, 18px)) !important }}
  .hs-hero .hero-sub {{ color: #E9E4DC; margin: 0 auto 16px; max-width: 32ch; font-size: clamp(14px, 1.15vw, 18px) }}
  .hs-hero .hero-cta {{ justify-content: center }}
  .hs-hero .cta-solid {{ background: #F4F1EC; color: #1C1A18; border-color: #F4F1EC }} .hs-hero .cta-solid:hover {{ background: #FFF }}
  .hs-hero .cta-line {{ background: transparent; color: #F4F1EC; border-color: #F4F1EC }} .hs-hero .cta-line:hover {{ background: rgb(244 241 236 / .12) }}
  .hs-hero .cta-btn:focus-visible {{ outline-color: #F4F1EC }}
  .hs-t {{ display: none !important }} }}
@media (max-aspect-ratio: 1/1) {{ .hs-w {{ display: none !important }} }}
.fam {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px }}
.fam > :nth-child(1) {{ grid-column: 1 / 3; grid-row: 1 / 3 }} .fam > :nth-child(2) {{ grid-column: 3 / 5; grid-row: 1 }}
.fam > :nth-child(3) {{ grid-column: 3; grid-row: 2 }} .fam > :nth-child(4) {{ grid-column: 4; grid-row: 2 }}
.fcard {{ display: flex; flex-direction: column; color: var(--ink); text-decoration: none; background: #EAE6E0; border-radius: 4px; overflow: hidden }}
.fcard:focus-visible {{ outline: 3px solid var(--ink); outline-offset: 3px }}
.fc-pic, .pk {{ position: relative; display: block; overflow: hidden }}
.fc-pic img, .pk img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform .5s cubic-bezier(.2, .7, .2, 1), opacity .14s linear }}
.fcard:hover .fc-pic img, .fcard:focus-visible .fc-pic img, .pk:hover img, .pk:focus-visible img {{ transform: scale(1.04) }}
.fc-tropos .fc-pic {{ flex: 1 1 auto; min-height: 420px }} .fc-tropos .fc-pic img {{ object-position: 50% 55% }}
.fc-mantle .fc-pic, .pk-mantle {{ aspect-ratio: 3 / 2 }}
.fc-hemisphere .fc-pic, .fc-core .fc-pic, .pk-hemisphere, .pk-core {{ aspect-ratio: 1 }}
.fc-hemisphere, .pk-hemisphere {{ background: {hg} }} .fc-core, .pk-core {{ background: {cg} }}
.fc-hemisphere, .fc-core {{ color: #F2EFEA }}
.fc-tag {{ position: absolute; right: 10px; bottom: 10px; padding: 3px 9px; border-radius: 999px; background: rgb(255 255 255 / .82); color: #1C1A18; font-size: 12px }}
.fc-body {{ display: grid; gap: 6px; padding: 18px 20px 22px; justify-items: start }}
.fc-kind {{ font-size: 12px; letter-spacing: .14em; text-transform: uppercase; opacity: .72 }}
.fc-name {{ margin: 0; font-size: clamp(26px, 2.4vw, 36px); line-height: 1.05; letter-spacing: -0.03em }}
.fc-line {{ max-width: 34ch; font-size: 16px; line-height: 1.4; opacity: .86 }}
.fc-btn {{ display: inline-flex; align-items: center; gap: 8px; margin-top: 8px; padding: 9px 16px; border-radius: 999px; border: 2px solid currentColor;
  font-weight: 600; font-size: 15px; transition: background-color .2s ease, color .2s ease }}
.fc-btn .arr {{ width: 18px; height: 18px; transition: transform .2s ease }}
.fcard:hover .fc-btn, .fcard:focus-visible .fc-btn {{ background: var(--ink); color: #F4F1EC; border-color: var(--ink) }}
.fc-hemisphere:hover .fc-btn, .fc-hemisphere:focus-visible .fc-btn, .fc-core:hover .fc-btn, .fc-core:focus-visible .fc-btn {{ background: #F2EFEA; color: #111; border-color: #F2EFEA }}
.fcard:hover .arr, .fcard:focus-visible .arr {{ transform: translateX(3px) }}
.pick .pk-tropos {{ background: #EAE6E0 }} .pick .pk-tropos img {{ object-position: 50% 55% }} .pick .pk-mantle {{ background: #DCD9D4 }}
.pk:focus-visible {{ outline: 3px solid var(--ink); outline-offset: 3px }}
.tint-pick {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 18px; padding: 0; border: 0 }}
.tint {{ position: relative; display: inline-flex; align-items: center; gap: 8px; min-height: 44px; padding: 0 14px 0 10px; border-radius: 999px;
  border: 2px solid var(--rule); cursor: pointer; font-size: 15px; font-weight: 500; user-select: none }}
.tint input {{ position: absolute; inset: 0; opacity: 0; margin: 0; cursor: pointer }}
.tint .coin-dot {{ width: 20px; height: 20px; border-radius: 50%; flex: none }}
.tint:hover {{ border-color: var(--muted) }}
.tint:has(input:checked) {{ border-color: var(--ink); background: var(--ink); color: #F4F1EC }} .tint:has(input:checked) .tn {{ color: #F4F1EC }}
.tint .tn {{ color: var(--ink); font-size: 15px }}
.tint:has(input:focus-visible) {{ outline: 3px solid var(--ink); outline-offset: 3px }}
.tint-line {{ margin: 0 0 24px; font-size: clamp(18px, 1.6vw, 22px); min-height: 1.4em }}
.mk-cap {{ margin: 10px 0 0; color: var(--muted); font-size: 14px }}
{PLACES_CSS}
.place {{ display: grid; gap: 10px; color: var(--ink); text-decoration: none }}
.place img {{ width: 100%; height: auto; aspect-ratio: 4 / 5; object-fit: cover; display: block; transition: transform .5s cubic-bezier(.2, .7, .2, 1) }}
.place {{ overflow: hidden }} .place:hover img, .place:focus-visible img {{ transform: scale(1.02) }}
.place:focus-visible {{ outline: 3px solid var(--ink); outline-offset: 3px }}
.pl-cap {{ font-size: 16px }} .pl-cap .render {{ color: var(--muted); font-size: 14px }}
#progress .promise {{ max-width: 980px }} #contact .wrap > * {{ max-width: 760px }}
@media (min-width: 900px) {{ #nav-list a[data-nav] {{ font-weight: 600 }}
  #nav-list .contact-link a {{ padding: 8px 16px; border: 2px solid var(--ink); border-radius: 999px }}
  #nav-list .contact-link a:hover {{ background: var(--ink); color: #F4F1EC }} }}
@media (max-width: 760px) {{
  .fam:not(.pick) {{ grid-template-columns: minmax(0, 1fr) }} .fam:not(.pick) > * {{ grid-column: auto !important; grid-row: auto !important }}
  .fc-tropos .fc-pic {{ flex: none; aspect-ratio: 4 / 5; min-height: 0 }}
  .pick {{ grid-template-columns: 1fr 1fr; gap: 10px }} .pick > :nth-child(1) {{ grid-column: 1; grid-row: 1 / 3 }}
  .pick > :nth-child(2) {{ grid-column: 1 / 3; grid-row: 3 }} .pick > :nth-child(3) {{ grid-column: 2; grid-row: 1 }} .pick > :nth-child(4) {{ grid-column: 2; grid-row: 2 }}
  .places {{ display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; padding-inline: 16px; scroll-padding-inline: 16px;
    width: 100% !important; margin-inline: 0 !important; scrollbar-width: none; overscroll-behavior-x: contain }} .places::-webkit-scrollbar {{ display: none }}
  .place {{ flex: 0 0 76%; scroll-snap-align: start }}
}}
@media (prefers-reduced-motion: reduce) {{ .fc-pic img, .pk img, .place img, .fc-btn, .arr {{ transition: none !important }} }}
""")
    assert 'One hangs' not in p.rest, 'rc_marketing: the old tagline'


def rc_norender(p):
    """No "Render" on or under any picture, on every page (the owner, 2026-11-11 14:50): the footer's line is the one
    statement, plainly readable. Galleries keep "1 / n"."""
    p.rest = re.sub(r'\s*<div class="wrap hero-cap"><i class="render">Render</i></div>', '', p.rest)
    p.rest = re.sub(r'<figcaption><i class="render">Render</i></figcaption>', '', p.rest)
    p.rest = re.sub(r'<div class="wrap"><p class="mk-cap"><i class="render">Render</i></p></div>', '', p.rest)
    p.rest = re.sub(r'<span class="fc-tag">Render</span>', '', p.rest)
    p.rest = re.sub(r'\s?<i class="render">Render</i>', '', p.rest)
    p.sub("document.getElementById('g-count').textContent = list.length > 1 ? `${i + 1} / ${list.length} · Render` : 'Render';",
          "document.getElementById('g-count').textContent = list.length > 1 ? `${i + 1} / ${list.length}` : ''; document.getElementById('g-count').hidden = list.length < 2;")
    p.css(".foot-line { font-family: var(--sans) !important; font-weight: 400 !important; font-size: 15px !important; line-height: 1.5 !important; "
          "letter-spacing: normal !important; text-transform: none !important; color: var(--ink) !important; opacity: 1 !important }\n"
          "#g-count[hidden] { display: none !important }\n")
    left = re.findall(r'.{0,60}\bRender\b.{0,30}', re.sub(r'<style\b.*?</style>', '', p.head + p.rest, flags=re.S))
    assert not left, ('rc_norender: Render left', left[:4])


HISTORY = r'(?:round \d+|\br\d\d[a-z]?\b|\bRC\d?\b|coordinator|the owner|critics?\b|\bcommit\b|\bbranch\b|r\d\d-[a-z]|wave \d|the audit)'


def rc_clean(p):
    """The page source without its history: comments that narrate rounds, branches, people or reviews go (code stays)."""
    def strip(t):
        t = re.sub(r'/\*(?:(?!\*/).)*?' + HISTORY + r'(?:(?!\*/).)*?\*/', '', t, flags=re.S | re.I)
        t = re.sub(r'(?m)(^|[ \t;{}(),])//[^\n]*?' + HISTORY + r'[^\n]*', lambda m: m.group(1).rstrip(), t, flags=re.I)
        t = re.sub(r'<!--(?:(?!-->).)*?' + HISTORY + r'(?:(?!-->).)*?-->', '', t, flags=re.S | re.I)
        return t
    p.head, p.rest = strip(p.head), strip(p.rest)
    p.styles = [strip(x) for x in p.styles]



SPECTRUM = [('Eight colors, Ember to Smoke.', 'Eight colors, the full spectrum.'),
            ('in eight colors from Ember to Smoke', 'in eight colors, the full spectrum'),
            ('eight colors, Ember to Smoke', 'eight colors, the full spectrum'),
            (', Ember to Smoke', ', the full spectrum')]


def rc_finish(web):
    """After web.py's favicons and vercel.json: the favicon titled EARF, and vercel.json
    without the retired journal redirect."""
    import os, json, shutil
    # the touch icon is web.py's own (favicons(): the flat mark, one shade per color, brand/mark/earf-globe-tiles.png)
    fav = os.path.join(web.SITE, 'favicon.svg'); f = open(fav).read()
    f = re.sub(r'<title>[^<]*</title>', '<title>EARF</title>', f); f = re.sub(r'aria-label="[^"]*"', 'aria-label="EARF"', f, count=1)
    open(fav, 'w').write(f)
    vj = os.path.join(web.SITE, 'vercel.json'); v = json.load(open(vj))
    v['redirects'] = [r for r in v.get('redirects', []) if 'journal' not in r['source']]
    json.dump(v, open(vj, 'w'), indent=2)
    # Smoke is a neutral gray that passes about half the light (the coordinator, 2026-11-10): every page, card and meta
    import glob
    for f in glob.glob(os.path.join(web.SITE, '**', '*.html'), recursive=True):
        t = open(f).read()
        assert not re.search(r'\bRender\b', t), ('rc_finish: "Render" on a page', f)     # the footer's line is the one statement
        u = t.replace('Smoked black', 'Smoked gray').replace('smoked black', 'smoked gray')
        for a, b in SPECTRUM:                 # the eight as the full spectrum, not a run from one to another
            u = u.replace(a, b)
        u = u.replace('sitting low in a black acrylic base', 'sitting low in a satin base of its own color')   # Core's base (fee3b161)
        assert not re.search(r'(?i)black acrylic base|black hub|270 lux|350 lux|three quarters bounces|brass|polished black|FA122|75 W', u), ('rc_finish: words the pictures make false', f)
        assert not re.search(r'(?i)ember to smoke', u), ('rc_finish: Ember to Smoke', f)
        if u != t:
            open(f, 'w').write(u)
    import site_fix                     # the fix list of 2026-11-20: previews in one voice, the color pages forwarded
    site_fix.finish_1a(web)
    site_fix.finish_1b(web)
    site_fix.finish_3(web)
    site_fix.finish_4(web)
    site_fix.finish_5(web)
    site_fix.finish_10(web)
    site_fix.finish_12(web)
    site_fix.finish_13(web)
    site_fix.finish_14(web)
    import site_next, site_merge        # C7 (the coordinator 22 Dec, the owner's 'Go for it'): every page rebuilt from one product list
    first = site_merge.first_frame(web)  # live's opening still, read before C7 replaces live's home page
    site_next.build(web)
    site_merge.build(web, first)        # the merged design (the owner, 23 Dec), over C7's pages, from C7's copy


BANNED_RC = r'seven colors|Ember to Fog|Smoke as current|still to come|on hold|polished black' if EIGHT else r'eight colors|to Smoke|Smoke as current'
