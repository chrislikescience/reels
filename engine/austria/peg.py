# Flat "peg" characters in the owner's reference style: big round head, two dot eyes, block body, one curved line arm.
import math, cairocffi as C
def _rgb(h, a=1.):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
INK = (.08, .08, .1, 1)
SKIN = '#fbe9df'
def _stroke(c, w=2.6):
    c.set_source_rgba(*INK); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
def _fill_stroke(c, col, w=2.6, shade=True):
    c.set_source_rgba(*_rgb(col)); c.fill_preserve(); _stroke(c, w)
def _rr_body(c, x0, y0, w, h, rt=14):
    c.new_path(); c.move_to(x0, y0 + h); c.line_to(x0 + 2, y0 + rt); c.curve_to(x0 + 2, y0 + 2, x0 + rt, y0, x0 + rt + 4, y0)
    c.line_to(x0 + w - rt - 4, y0); c.curve_to(x0 + w - rt, y0, x0 + w - 2, y0 + 2, x0 + w - 2, y0 + rt); c.line_to(x0 + w, y0 + h); c.close_path()
def peg(c, x, y, h, sp, t=0., look=1, bob=0., ph=0., arm=0., talk=0., k=1., shadow=True, blink_seed=0.):
    """draw a peg character with feet-centre at (x,y), total height h. look=+1 faces right, -1 left.
    sp keys: body, belt, collar, buttons, sash, suspenders, vest, apron, scarf, hat, hair, beard, moustache, chops, bald, item, item_col, medals"""
    if k <= .01 or h <= 2: return
    s = h / 440. * k
    yb = -abs(math.sin(t * 6 + ph)) * bob * 10
    if shadow:
        c.save(); c.translate(x, y + 2); c.scale(80 * s, 14 * s)
        g = C.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, .35); g.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(g); c.arc(0, 0, 1, 0, 6.3); c.fill(); c.restore()
    c.save(); c.translate(x, y + yb * s); c.scale(s * look, s)  # local coords: feet at (0,0), up is negative y
    bw, bh = 150, 250; x0, y0 = -bw / 2, -bh
    body = sp.get('body', '#ffffff')
    # --- body
    _rr_body(c, x0, y0, bw, bh); _fill_stroke(c, body)
    c.save(); _rr_body(c, x0, y0, bw, bh); c.clip()
    c.rectangle(x0 + bw * .62, y0, bw, bh); c.set_source_rgba(0, 0, 0, .07); c.fill()   # side shade
    if sp.get('vest'):
        c.move_to(x0, y0); c.line_to(-22, y0); c.line_to(-8, y0 + bh * .62); c.line_to(x0, y0 + bh * .62); c.close_path(); c.set_source_rgba(*_rgb(sp['vest'])); c.fill()
        c.move_to(-x0, y0); c.line_to(22, y0); c.line_to(8, y0 + bh * .62); c.line_to(-x0, y0 + bh * .62); c.close_path(); c.fill()
    if sp.get('apron'):
        c.rectangle(-48, y0 + bh * .42, 96, bh * .58); c.set_source_rgba(*_rgb(sp['apron'])); c.fill_preserve(); _stroke(c, 2)
        for i in range(5): c.arc(-34 + i * 17, y0 + bh * .7, 5, 0, 6.3); c.set_source_rgba(*_rgb(sp.get('apron_dot', '#c23b30'))); c.fill()
    if sp.get('lower'):
        c.rectangle(x0, y0 + bh * .66, bw, bh); c.set_source_rgba(*_rgb(sp['lower'])); c.fill_preserve(); _stroke(c, 2)
    if sp.get('suspenders'):
        for xx in (-32, 32): c.rectangle(xx - 6, y0, 12, bh * .66); c.set_source_rgba(*_rgb(sp['suspenders'])); c.fill()
    if sp.get('sash'):
        c.move_to(x0, y0 + 30); c.line_to(x0 + 30, y0); c.line_to(-x0, y0 + bh * .62); c.line_to(-x0 - 30, y0 + bh * .66); c.close_path(); c.set_source_rgba(*_rgb(sp['sash'])); c.fill()
    if sp.get('belt'):
        c.rectangle(x0, y0 + bh * .62, bw, 16); c.set_source_rgba(*_rgb(sp['belt'])); c.fill(); c.rectangle(-10, y0 + bh * .62 - 2, 20, 20); c.set_source_rgba(*_rgb('#d8b44a')); c.fill()
    if sp.get('buttons'):
        for i in range(5): c.arc(0, y0 + 26 + i * 30, 4.2, 0, 6.3); c.set_source_rgba(*_rgb(sp['buttons'])); c.fill()
    if sp.get('medals'):
        for i, col in enumerate(('#d8b44a', '#c23b30', '#d8b44a')): c.arc(-40 + i * 14, y0 + 46, 7, 0, 6.3); c.set_source_rgba(*_rgb(col)); c.fill_preserve(); _stroke(c, 1.5)
    if sp.get('collar'):
        c.rectangle(x0, y0, bw, 18); c.set_source_rgba(*_rgb(sp['collar'])); c.fill()
    if sp.get('epaulettes'):
        for xx in (x0 - 4, -x0 - 30): c.rectangle(xx, y0 + 2, 34, 12); c.set_source_rgba(*_rgb(sp['epaulettes'])); c.fill()
    if sp.get('hoodie'):
        c.move_to(-30, y0); c.curve_to(-25, y0 + 40, 25, y0 + 40, 30, y0); c.set_source_rgba(0, 0, 0, .25); c.set_line_width(5); c.stroke()
        c.rectangle(-40, y0 + bh * .5, 80, 50); c.set_source_rgba(0, 0, 0, .12); c.fill()
    c.restore()
    _rr_body(c, x0, y0, bw, bh); _stroke(c)
    # --- head
    hr = 96; hx, hy = 0, y0 - hr + 34
    if sp.get('scarf'):  # headscarf behind head
        c.move_to(hx - hr - 6, hy + 20); c.curve_to(hx - hr - 20, hy + hr + 30, hx + hr + 20, hy + hr + 30, hx + hr + 6, hy + 20); c.close_path(); _fill_stroke(c, sp['scarf'])
    c.arc(hx, hy, hr, 0, 6.3); _fill_stroke(c, sp.get('skin', SKIN))
    # hair / bald
    hair = sp.get('hair')
    if hair:
        c.save(); c.arc(hx, hy, hr, 0, 6.3); c.clip()
        c.move_to(hx - hr, hy - 10); c.curve_to(hx - hr * .6, hy - hr * .55, hx + hr * .2, hy - hr * .35, hx + hr * .15, hy - hr * 1.2); c.line_to(hx - hr * 1.2, hy - hr * 1.2); c.close_path()
        c.set_source_rgba(*_rgb(hair)); c.fill(); c.restore()
    if sp.get('chops'):  # mutton chops hugging the lower cheeks
        for sx in (-1, 1):
            c.move_to(hx + sx * hr * .98, hy + 0); c.curve_to(hx + sx * hr * .98, hy + 55, hx + sx * hr * .75, hy + 85, hx + sx * hr * .45, hy + 88)
            c.curve_to(hx + sx * hr * .55, hy + 60, hx + sx * hr * .7, hy + 30, hx + sx * hr * .78, hy - 5); c.close_path(); _fill_stroke(c, sp['chops'], 2)
    if sp.get('beard'):
        c.move_to(hx - hr * .85, hy + 20); c.curve_to(hx - hr * .8, hy + hr * 1.25, hx + hr * .8, hy + hr * 1.25, hx + hr * .85, hy + 20)
        c.curve_to(hx + hr * .4, hy + 60, hx - hr * .4, hy + 60, hx - hr * .85, hy + 20); c.close_path(); _fill_stroke(c, sp['beard'], 2)
    # eyes (look direction = +x in local coords)
    bl = 1. if (math.sin(t * 1.3 + blink_seed) < .985) else .15
    for ex in (28, 72):
        c.save(); c.translate(hx + ex - 20, hy - 6); c.scale(1, bl); c.arc(0, 0, 8.5, 0, 6.3); c.restore(); c.set_source_rgba(*INK); c.fill()
    if sp.get('brows'):
        c.set_line_width(5); c.set_source_rgba(*INK)
        for ex in (28, 72): c.move_to(hx + ex - 34, hy - 30 + (4 if sp['brows'] == 'angry' and ex == 28 else 0)); c.line_to(hx + ex - 6, hy - 30 + (6 if sp['brows'] == 'angry' and ex == 72 else 0)); c.stroke()
    if sp.get('moustache'):
        c.move_to(hx + 4, hy + 30); c.curve_to(hx + 30, hy + 18, hx + 58, hy + 22, hx + 76, hy + 40); c.curve_to(hx + 52, hy + 38, hx + 30, hy + 44, hx + 4, hy + 40); c.close_path(); _fill_stroke(c, sp['moustache'], 2)
    if talk > .05:
        c.save(); c.translate(hx + 44, hy + 46); c.scale(1, .3 + talk); c.arc(0, 0, 11, 0, 6.3); c.restore(); c.set_source_rgba(.3, .05, .05, 1); c.fill_preserve(); _stroke(c, 2)
    # hats
    hat = sp.get('hat'); hc = sp.get('hat_col', '#5a4632')
    if hat == 'cap':  # flat cap like the reference
        c.move_to(hx - hr * 1.0, hy - hr * .35); c.curve_to(hx - hr * .9, hy - hr * 1.25, hx + hr * 1.1, hy - hr * 1.2, hx + hr * 1.25, hy - hr * .45); c.curve_to(hx + hr * .5, hy - hr * .55, hx - hr * .3, hy - hr * .5, hx - hr * 1.0, hy - hr * .35); c.close_path(); _fill_stroke(c, hc)
    elif hat == 'pickel':
        c.move_to(hx - hr * .95, hy - hr * .3); c.curve_to(hx - hr * .9, hy - hr * 1.2, hx + hr * .9, hy - hr * 1.2, hx + hr * .95, hy - hr * .3); c.line_to(hx + hr * 1.15, hy - hr * .25); c.line_to(hx - hr * .95, hy - hr * .3); c.close_path(); _fill_stroke(c, '#1d1d22')
        c.move_to(hx - 8, hy - hr * 1.02); c.line_to(hx, hy - hr * 1.5); c.line_to(hx + 8, hy - hr * 1.02); c.close_path(); _fill_stroke(c, '#d8b44a', 2)
        c.arc(hx + 8, hy - hr * .7, 16, 0, 6.3); _fill_stroke(c, '#d8b44a', 2)
    elif hat == 'shako':
        c.move_to(hx - hr * .75, hy - hr * .4); c.line_to(hx - hr * .65, hy - hr * 1.45); c.line_to(hx + hr * .65, hy - hr * 1.45); c.line_to(hx + hr * .75, hy - hr * .4); c.close_path(); _fill_stroke(c, '#1d1d22')
        c.move_to(hx + hr * .7, hy - hr * .4); c.line_to(hx + hr * 1.2, hy - hr * .32); c.line_to(hx + hr * .72, hy - hr * .55); c.close_path(); _fill_stroke(c, '#1d1d22', 2)
        c.arc(hx + 10, hy - hr * 1.0, 13, 0, 6.3); _fill_stroke(c, '#d8b44a', 2)
    elif hat == 'alpine':
        c.move_to(hx - hr * 1.15, hy - hr * .45); c.curve_to(hx - hr * .5, hy - hr * .65, hx + hr * .5, hy - hr * .65, hx + hr * 1.15, hy - hr * .45); c.curve_to(hx + hr * .6, hy - hr * .3, hx - hr * .6, hy - hr * .3, hx - hr * 1.15, hy - hr * .45); c.close_path(); _fill_stroke(c, hc)
        c.move_to(hx - hr * .65, hy - hr * .55); c.curve_to(hx - hr * .6, hy - hr * 1.3, hx + hr * .6, hy - hr * 1.3, hx + hr * .65, hy - hr * .55); c.close_path(); _fill_stroke(c, hc)
        c.rectangle(hx - hr * .64, hy - hr * .72, hr * 1.28, 14); c.set_source_rgba(*_rgb('#3b2a1a')); c.fill()
        c.move_to(hx - hr * .5, hy - hr * .72); c.curve_to(hx - hr * .9, hy - hr * 1.2, hx - hr * .75, hy - hr * 1.45, hx - hr * .55, hy - hr * 1.4); c.curve_to(hx - hr * .5, hy - hr * 1.1, hx - hr * .4, hy - hr * .9, hx - hr * .5, hy - hr * .72); c.close_path(); _fill_stroke(c, '#e8e0c8', 2)
    elif hat == 'helmet':  # GI / soviet style rounded helmet
        c.move_to(hx - hr * 1.05, hy - hr * .25); c.curve_to(hx - hr * 1.0, hy - hr * 1.3, hx + hr * 1.0, hy - hr * 1.3, hx + hr * 1.05, hy - hr * .25); c.close_path(); _fill_stroke(c, hc)
    elif hat == 'brodie':
        c.move_to(hx - hr * 1.3, hy - hr * .45); c.curve_to(hx - hr * .6, hy - hr * .6, hx + hr * .6, hy - hr * .6, hx + hr * 1.3, hy - hr * .45); c.curve_to(hx + hr * .8, hy - hr * 1.35, hx - hr * .8, hy - hr * 1.35, hx - hr * 1.3, hy - hr * .45); c.close_path(); _fill_stroke(c, hc)
    elif hat == 'kepi':
        c.move_to(hx - hr * .75, hy - hr * .45); c.line_to(hx - hr * .65, hy - hr * 1.15); c.line_to(hx + hr * .65, hy - hr * 1.15); c.line_to(hx + hr * .75, hy - hr * .45); c.close_path(); _fill_stroke(c, hc)
        c.rectangle(hx - hr * .65, hy - hr * 1.15, hr * 1.3, 20); c.set_source_rgba(*_rgb('#c23b30')); c.fill()
        c.move_to(hx + hr * .7, hy - hr * .45); c.line_to(hx + hr * 1.15, hy - hr * .4); c.line_to(hx + hr * .72, hy - hr * .58); c.close_path(); _fill_stroke(c, '#1d1d22', 2)
    elif hat == 'pilotka':
        c.move_to(hx - hr * .85, hy - hr * .55); c.line_to(hx - hr * .55, hy - hr * 1.15); c.line_to(hx + hr * .6, hy - hr * 1.08); c.line_to(hx + hr * .85, hy - hr * .55); c.close_path(); _fill_stroke(c, hc)
        c.arc(hx + 6, hy - hr * .78, 9, 0, 6.3); c.set_source_rgba(*_rgb('#c23b30')); c.fill()
    elif hat == 'feather':  # Hungarian hat with feather
        c.move_to(hx - hr * .95, hy - hr * .5); c.line_to(hx + hr * .95, hy - hr * .5); c.line_to(hx + hr * .6, hy - hr * 1.15); c.line_to(hx - hr * .6, hy - hr * 1.15); c.close_path(); _fill_stroke(c, '#1d1d22')
        c.move_to(hx - hr * .5, hy - hr * .9); c.curve_to(hx - hr * 1.2, hy - hr * 1.6, hx - hr * .6, hy - hr * 1.9, hx - hr * .3, hy - hr * 1.2); _fill_stroke(c, '#e8e0c8', 2)
    elif hat == 'fez':
        c.move_to(hx - hr * .55, hy - hr * .7); c.line_to(hx - hr * .45, hy - hr * 1.25); c.line_to(hx + hr * .45, hy - hr * 1.25); c.line_to(hx + hr * .55, hy - hr * .7); c.close_path(); _fill_stroke(c, '#c23b30')
    elif hat == 'bald':
        pass
    # arm (single curved line on the body, like the reference)
    a = arm
    c.move_to(-48, y0 + 40); c.curve_to(-62 - 20 * a, y0 + 80 - 50 * a, -58 - 40 * a, y0 + 120 - 90 * a, -44 - 50 * a, y0 + 160 - 140 * a)
    c.set_source_rgba(.13, .13, .22, 1); c.set_line_width(11); c.set_line_cap(C.LINE_CAP_ROUND); c.stroke()
    # held items
    it = sp.get('item')
    if it == 'rifle':
        c.save(); c.translate(78, y0 + 110); c.rotate(-.12)
        c.rectangle(-6, -120, 12, 250); _fill_stroke(c, '#6b4a2a', 2); c.rectangle(-3, -150, 6, 40); _fill_stroke(c, '#555555', 1.5); c.restore()
    elif it == 'pretzel':
        c.save(); c.translate(40, y0 + 120)
        for sx in (-1, 1): c.arc(sx * 18, 0, 22, 0, 6.3); c.set_source_rgba(*_rgb('#a8642a')); c.set_line_width(12); c.stroke()
        c.restore()
    elif it == 'flag_ch':
        c.save(); c.translate(70, y0 + 60); c.move_to(0, 0); c.line_to(0, -160); _stroke(c, 5)
        c.rectangle(0, -160, 70, 70); _fill_stroke(c, '#d52b1e', 2)
        c.rectangle(29, -150, 12, 50); c.rectangle(10, -131, 50, 12); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.restore()
    elif it == 'glass':
        c.save(); c.translate(60, y0 + 40); c.move_to(-14, -40); c.line_to(14, -40); c.line_to(6, 0); c.line_to(-6, 0); c.close_path(); _fill_stroke(c, '#f6e08a', 2); c.restore()
    c.restore()
# ---------- costumes
SPECS = {
    'franz': dict(body='#f4f1ea', lower='#c23b30', sash='#c23b30', buttons='#d8b44a', medals=1, collar='#c23b30', epaulettes='#d8b44a', hat='bald', chops='#f2f2f2', moustache='#f2f2f2', hair='#e8e8e8'),
    'bismarck': dict(body='#2f3e63', lower='#2f3e63', buttons='#d8b44a', collar='#c23b30', epaulettes='#d8b44a', hat='pickel', moustache='#eeeeee', brows='angry'),
    'prusoldier': dict(body='#2f3e63', lower='#1d1d22', buttons='#d8b44a', collar='#c23b30', belt='#1d1d22', hat='pickel', item='rifle'),
    'ausoldier': dict(body='#f4f1ea', lower='#8fb3d9', buttons='#d8b44a', belt='#1d1d22', hat='shako', item='rifle'),
    'folk_hu': dict(body='#ffffff', vest='#1d1d22', lower='#ffffff', belt='#c23b30', hat='feather', moustache='#3b2a1a', hair='#3b2a1a'),
    'folk_cz': dict(body='#ffffff', vest='#c23b30', apron='#1d1d22', apron_dot='#f2c230', scarf='#d84a3a', hair='#7a4a22'),
    'folk_hr': dict(body='#ffffff', vest='#c23b30', lower='#1d1d22', hat='fez', hair='#3b2a1a'),
    'gi': dict(body='#6b7445', lower='#6b7445', belt='#4a3a22', hat='helmet', hat_col='#5b6538'),
    'tommy': dict(body='#7a6a44', lower='#7a6a44', belt='#4a3a22', hat='brodie', hat_col='#5f5a3a'),
    'poilu': dict(body='#3f5b8a', lower='#3f5b8a', belt='#4a3a22', hat='kepi', hat_col='#2c3f66'),
    'soviet': dict(body='#7d7a4a', lower='#4a4a32', belt='#4a3a22', hat='pilotka', hat_col='#6d6a3c'),
    'austrian': dict(body='#8b8f86', collar='#2e6b3a', lower='#6b4a2a', suspenders='#3b2a1a', buttons='#d8b44a', hat='alpine', hat_col='#2e6b3a', brows='angry'),
    'german': dict(body='#3b4f7a', hoodie=1, lower='#2a2f3a', hair='#6b4a2a', item='pretzel'),
    'swiss': dict(body='#c23b30', lower='#2a2f3a', hair='#d9b36a', item='flag_ch'),
    'leader_us': dict(body='#1d1d22', collar='#ffffff', lower='#1d1d22', hair='#6b4a2a', item='glass'),
}
def char(c, name, x, y, h, **kw): peg(c, x, y, h, SPECS[name], **kw)

def prop(c, name, x, y, h, k=1., t=0., look=1):
    """flat props drawn in the same outline style; (x,y) = bottom centre"""
    if k <= .01: return
    s = h / 200. * k; c.save(); c.translate(x, y); c.scale(s * look, s)
    if name == 'schnitzel':
        c.move_to(-120, -20)
        for i, (px, py) in enumerate(((-100, -95), (-30, -120), (60, -110), (125, -60), (110, -5), (20, 10), (-80, 5))):
            c.curve_to(px - 20, py - 15, px + 20, py - 15, px, py)
        c.close_path(); _fill_stroke(c, '#d9a441', 3)
        for i in range(14): c.arc(-80 + (i * 37) % 180, -90 + (i * 23) % 80, 4, 0, 6.3); c.set_source_rgba(.55, .32, .1, .6); c.fill()
        c.move_to(20, -80); c.arc(20, -80, 38, math.pi, 0); c.close_path(); _fill_stroke(c, '#f6e04a', 3)
    elif name == 'train':
        c.rectangle(-150, -110, 170, 70); _fill_stroke(c, '#3b4f3a', 3)
        c.rectangle(20, -150, 80, 110); _fill_stroke(c, '#7a2e22', 3)
        c.rectangle(-130, -170, 30, 60); _fill_stroke(c, '#1d1d22', 3)
        c.move_to(-145, -170); c.line_to(-85, -170); c.line_to(-95, -190); c.line_to(-135, -190); c.close_path(); _fill_stroke(c, '#1d1d22', 3)
        c.rectangle(35, -135, 50, 40); _fill_stroke(c, '#f6e7a8', 2)
        for wx, r in ((-115, 26), (-50, 26), (60, 34)):
            c.arc(wx, -34, r, 0, 6.3); _fill_stroke(c, '#c23b30', 3); c.arc(wx, -34, 7, 0, 6.3); c.set_source_rgba(*INK); c.fill()
        c.move_to(-160, -40); c.line_to(-185, -10); c.line_to(-150, -10); c.close_path(); _fill_stroke(c, '#1d1d22', 2)
    elif name == 'treaty':
        c.rectangle(-110, -230, 220, 200); _fill_stroke(c, '#f2e2b8', 3)
        for yy in (-235, -35): c.save(); c.translate(0, yy); c.scale(1, .35); c.arc(-112, 0, 22, 0, 6.3); c.arc(112, 0, 22, 0, 6.3); c.restore()
        c.rectangle(-125, -245, 250, 22); _fill_stroke(c, '#e4cf98', 3); c.rectangle(-125, -45, 250, 22); _fill_stroke(c, '#e4cf98', 3)
        for i in range(6): c.move_to(-80, -200 + i * 22); c.line_to(80 - (i % 2) * 40, -200 + i * 22); c.set_source_rgba(.4, .3, .2, .6); c.set_line_width(4); c.stroke()
        c.arc(60, -70, 26, 0, 6.3); _fill_stroke(c, '#c23b30', 3)
    c.restore()
