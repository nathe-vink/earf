# One value per color: the wash is the acrylic swatch. Each color also has a deep and a pale tone of itself,
# an ink for each tone, a block (the footnote block) and a button, a bright tint for names set on the night ground,
# and the logo ink chosen by contrast (white #F6F5F2 or black #1C1A18, the brand's own one-color marks).
PAPER, NIGHT = '#F2EFEA', '#121114'          # the brand's grounds (card: paper #F2EFEA, ink #121114)
LOGO = {'white': '#F6F5F2', 'black': '#1C1A18'}  # fills of earth-discs-white.svg / earth-discs-black.svg
COLORS = [
 # c, Tropos file key, name, acrylic, wash, ink, deep, on_deep, pale, on_pale, blk_bg, blk_fg, btn_bg, btn_fg, hi(on night)
 dict(c='ember',  key='red',    name='Ember',  acrylic='Translucent red',
      wash='#B30F0C', ink='#FFF1E8', deep='#4B0907', on_deep='#FFE3D8', pale='#F6DDD4', on_pale='#5C0D0A',
      blk='#B30F0C', blk_ink='#FFF1E8', btn='#FFF1E8', btn_ink='#8E0B09', hi='#FF7262'),
 dict(c='dust',   key='orange', name='Dust',   acrylic='Translucent orange',
      wash='#DF6C1F', ink='#1E0C02', deep='#4A1E06', on_deep='#FCE4CF', pale='#F8E2CE', on_pale='#4A1E06',
      blk='#DF6C1F', blk_ink='#1E0C02', btn='#1E0C02', btn_ink='#FBD9BD', hi='#FF9A54'),
 dict(c='acid',   key='amber',  name='Acid',   acrylic='Translucent golden yellow',
      wash='#D3C720', ink='#1A1903', deep='#383506', on_deep='#F2EEB6', pale='#F3EFC1', on_pale='#383506',
      blk='#D3C720', blk_ink='#1A1903', btn='#1A1903', btn_ink='#EDE68A', hi='#E3D940'),
 dict(c='poison', key='green',  name='Poison', acrylic='Translucent bottle green',
      wash='#08702A', ink='#EFF8EA', deep='#062B13', on_deep='#D4EDD0', pale='#DCEFD8', on_pale='#062B13',
      blk='#08702A', blk_ink='#EFF8EA', btn='#EFF8EA', btn_ink='#064F1E', hi='#5BCB7B'),
 dict(c='ice',    key='blue',   name='Ice',    acrylic='Translucent ice blue',
      wash='#1464B8', ink='#F2F7FF', deep='#0B2B53', on_deep='#DCE9FA', pale='#DFEAF8', on_pale='#0B2B53',
      blk='#1464B8', blk_ink='#F2F7FF', btn='#F2F7FF', btn_ink='#0F4E92', hi='#69B1F8'),
 dict(c='haze',   key='violet', name='Haze',   acrylic='Translucent violet',
      wash='#5520B8', ink='#F5EFFF', deep='#230F4C', on_deep='#E6DDFB', pale='#E7E0FA', on_pale='#230F4C',
      blk='#5520B8', blk_ink='#F5EFFF', btn='#F5EFFF', btn_ink='#4A17A6', hi='#B095FF'),
 # Fog: water-clear acrylic in a sea fog. A cool fog blue, a slate deep, and a slate block and button.
 dict(c='fog',    key='ice',    name='Fog',    acrylic='Water-clear',
      wash='#BFCDD6', ink='#12202A', deep='#2A3A45', on_deep='#E3ECF1', pale='#EAF0F3', on_pale='#22323C',
      blk='#2A3A45', blk_ink='#E3ECF1', btn='#2A3A45', btn_ink='#E3ECF1', hi='#D3E2EA'),
 # Smoke: smoked gray acrylic by a fire. Charcoal, with the fire's orange for the block and the button.
 dict(c='smoke',  key='black',  name='Smoke',  acrylic='Smoked gray',
      wash='#2D2A2B', ink='#F3EDE6', deep='#151314', on_deep='#EAE3DB', pale='#E4DED7', on_pale='#2D2A2B',
      blk='#F08A3E', blk_ink='#1D0F06', btn='#F08A3E', btn_ink='#1D0F06', hi='#B9B2AB'),
]
BY = {d['c']: d for d in COLORS}

def lum(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def cr(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def logo_ink(bg):
    w, k = cr(LOGO['white'], bg), cr(LOGO['black'], bg)
    return ('white', w) if w >= k else ('black', k)
