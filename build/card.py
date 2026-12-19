"""The R-334 FLOOR cards: floor tables -> checked model -> pictures, positioned .html twins, layout records and elements.tsv.
Imported by rebuild.py. Changed from design_round1/build/card.py (kept beside it as card_design_round1.py): reads the FLOOR tables,
draws cards 1, 2 (two pages) and 3 in the look of docs/figure_look_frontier_ledger_20261218/LOOK.md, prints every number as a floor
("at least", "more than", amounts rounded DOWN). Every colour, font and size is in THEME below: one edit there."""
import csv, hashlib, json, math, re
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_FLOOR
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ======================= THE ONE TABLE OF COLOURS, FONTS AND SIZES (LOOK.md section 2 and 3) =======================
THEME = {
    'paper': '#faf9f5', 'ink': '#141413', 'ink2': '#4a4843', 'muted': '#77736a', 'rule': '#e1dcd0', 'accent': '#c96442',
    'blue': '#275a82', 'red': '#b04130', 'grey': '#77736a', 'grey_bar': '#a8a398',
    'serif': ('newsreader.woff2', 'Newsreader'), 'sans': ('inter.woff2', 'Inter'),
    'serif_weight': 650,
    'size': {'small': 70, 'row': 76, 'title': 124, 'big': 200, 'sub': 78},
}
# ======================================================================================================================
BUILD = Path(__file__).resolve().parent
FONTS = BUILD / 'fonts'
W = 3000
M = 135                      # LOOK: about 4.5 percent of the width each side
MAXH = int(W * 1.25)
PAPER, INK, INK2, MUTED, RULE, ACC = (THEME[k] for k in ('paper', 'ink', 'ink2', 'muted', 'rule', 'accent'))
COL = {'blue': THEME['blue'], 'red': THEME['red'], 'grey': THEME['grey_bar']}
TEXTCOL = {'blue': THEME['blue'], 'red': THEME['red'], 'grey': THEME['grey']}
SM, RW, TT, BG, SB = (THEME['size'][k] for k in ('small', 'row', 'title', 'big', 'sub'))
COLOURS = ['blue', 'red', 'grey']
TICK = 24
MIN_TEXT = SM

REQUIRED = {
    'by_category_colour.tsv': ['category', 'colour', 'cycle', 'lines', 'dollars', 'refund_lines', 'refund_dollars'],
    'recipients.tsv': ['destination_id', 'cycle', 'name', 'category', 'colour', 'step', 'lines', 'dollars', 'leadership_pac',
                       'master_mark', 'ie_lines_not_deduplicated', 'primary_only_words'],
    'largest_lines.tsv': ['rank', 'layer', 'line_key', 'date', 'amount', 'filer_id', 'destination_id', 'destination_name', 'category',
                          'colour', 'colour_step', 'identity_class', 'reason', 'file_number', 'image_number'],
    'colour_ladder.tsv': ['destination_id', 'cycle', 'colour', 'step'],
    'lines.tsv': ['layer', 'category', 'colour', 'counted', 'destination_id', 'date', 'amount', 'cycle', 'line_key'],
    'names_glossed.tsv': ['destination_id', 'name_as_filed', 'status', 'gloss_printed', 'source_table', 'source_rows'],
}
AGGS = ('ALL', 'ALL_FEDERAL', 'ALL_STATES', 'ALL_LOCAL')
N_TOP = 20


class Stop(Exception):
    pass


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = rows[0]
    return head, [dict(zip(head, r)) for r in rows[1:] if r]


def read_frozen(p):
    want = {}
    for line in Path(p).read_text(encoding='utf-8').splitlines():
        if line.strip():
            h, n = line.split(None, 1); want[n.strip().lstrip('*')] = h
    return want


def load(table_dir, frozen):
    td = Path(table_dir); want = read_frozen(frozen)
    for n in REQUIRED:
        if n not in want: raise Stop(f'{n} is not listed in {frozen}')
    for n, h in want.items():
        if not (td / n).exists(): raise Stop(f'{n} listed in {frozen} is not in {td}')
        if sha(td / n) != h: raise Stop(f'checksum of {n} differs from {frozen}')
    T = {}
    for n, cols in REQUIRED.items():
        head, rows = tsv(td / n)
        miss = [c for c in cols if c not in head]
        if miss: raise Stop(f'{n} lacks the columns {miss} of READ_THIS_FORMAT_1')
        for i, r in enumerate(rows): r['_row'] = i + 2
        T[n] = rows
    return T


def names_table(fn, key):
    head, rows = tsv(BUILD / fn)
    return {r[key]: r for r in rows}


def step_parts(s):
    """A floor step is one step, or 'A:<step>;B:<step>' where the two counts name different steps for the same colour."""
    return [re.sub(r'_\d{4}$', '_YYYY', re.sub(r'^[AB]:', '', p)) for p in s.split(';')]


def money(s, where):
    try:
        return D(s)
    except Exception:
        raise Stop(f'not an amount: {s!r} in {where}')


def model(T):
    """Recount every number from the tables and cross-check the tables against one another; a difference stops."""
    cats = names_table('categories.tsv', 'category'); steps = names_table('steps.tsv', 'step')
    bcc, rec, lad, big, lines = (T[n] for n in ('by_category_colour.tsv', 'recipients.tsv', 'colour_ladder.tsv', 'largest_lines.tsv', 'lines.tsv'))
    for r in bcc:
        if r['category'] not in cats and r['category'] not in AGGS:
            raise Stop(f"unknown category {r['category']!r} (by_category_colour.tsv line {r['_row']}): add it to build/categories.tsv")
        if r['colour'] not in COLOURS + ['ALL']: raise Stop(f"unknown colour {r['colour']!r} (by_category_colour.tsv line {r['_row']})")
    for r in rec:
        if r['category'] not in cats: raise Stop(f"unknown category {r['category']!r} (recipients.tsv line {r['_row']}): add it to build/categories.tsv")
        if r['colour'] not in COLOURS: raise Stop(f"unknown colour {r['colour']!r} (recipients.tsv line {r['_row']})")
        for p in step_parts(r['step']):
            if p not in steps: raise Stop(f"unknown colour step {r['step']!r} (recipients.tsv line {r['_row']}): add it to build/steps.tsv")
    B = {}
    for r in bcc:
        k = (r['category'], r['colour'], r['cycle'])
        if k in B: raise Stop(f'by_category_colour.tsv holds {k} twice')
        B[k] = (int(r['lines']), money(r['dollars'], f"by_category_colour.tsv line {r['_row']}"))
    get = lambda k: B.get(k, (0, D(0)))
    real = sorted({r['category'] for r in bcc if r['category'] in cats} | {r['category'] for r in rec})
    cycles = sorted({r['cycle'] for r in bcc if r['cycle'] != 'ALL'} | {r['cycle'] for r in rec})
    for c in cycles:
        if not re.fullmatch(r'\d{4}', c) or int(c) % 2: raise Stop(f'cycle {c!r} is not an even four-digit year')
    for cat in real:
        for col in COLOURS + ['ALL']:
            cols = COLOURS if col == 'ALL' else [col]
            s = [sum(get((cat, c2, cy))[i] for cy in cycles for c2 in cols) for i in (0, 1)]
            if (cat, col, 'ALL') in B and list(B[(cat, col, 'ALL')]) != s:
                raise Stop(f'recount differs: {cat}/{col}: the cycle rows add to {s}, the ALL row says {list(B[(cat, col, "ALL")])}')
    groups = (('ALL', real), ('ALL_FEDERAL', [c for c in real if cats[c]['federal'] == '1']),
              ('ALL_STATES', [c for c in real if c.startswith('state_')]), ('ALL_LOCAL', [c for c in real if c.startswith('local_')]))
    for agg, members in groups:
        for col in COLOURS + ['ALL']:
            for cy in cycles + ['ALL']:
                cols = COLOURS if col == 'ALL' else [col]; cys = cycles if cy == 'ALL' else [cy]
                s = [sum(get((c, c2, y))[i] for c in members for c2 in cols for y in cys) for i in (0, 1)]
                if (agg, col, cy) in B and list(B[(agg, col, cy)]) != s:
                    raise Stop(f'recount differs: {agg}/{col}/{cy}: the categories add to {s}, the row says {list(B[(agg, col, cy)])}')
    if ('ALL', 'ALL', 'ALL') not in B: raise Stop('by_category_colour.tsv has no ALL/ALL/ALL row (the floor)')
    R = {}
    for r in rec:
        k = (r['category'], r['colour'], r['cycle']); a = R.setdefault(k, [0, D(0)])
        a[0] += int(r['lines']); a[1] += money(r['dollars'], f"recipients.tsv line {r['_row']}")
    for cat in real:
        for col in COLOURS:
            for cy in cycles:
                if list(get((cat, col, cy))) != R.get((cat, col, cy), [0, D(0)]):
                    raise Stop(f'recount differs: recipients.tsv adds to {R.get((cat, col, cy), [0, 0])} for {cat}/{col}/{cy}, by_category_colour.tsv says {list(get((cat, col, cy)))}')
    seen = set()
    for r in rec:
        k = (r['destination_id'], r['cycle'])
        if k in seen: raise Stop(f'recipients.tsv holds {k} twice')
        seen.add(k)
    # the floor lines add to the floor, to the cent, and to each recipient-cycle
    ls = sum((money(r['amount'], f"lines.tsv line {r['_row']}") for r in lines), D(0))
    if any(r['counted'] != '1' for r in lines): raise Stop('lines.tsv holds a line not counted by both')
    if ls != B[('ALL', 'ALL', 'ALL')][1]: raise Stop(f'recount differs: lines.tsv adds to {ls}, by_category_colour.tsv ALL/ALL/ALL says {B[("ALL", "ALL", "ALL")][1]}')
    LR = {}
    for r in lines: LR[(r['destination_id'], r['cycle'])] = LR.get((r['destination_id'], r['cycle']), D(0)) + D(r['amount'])
    for r in rec:
        if LR.get((r['destination_id'], r['cycle'])) != D(r['dollars']):
            raise Stop(f"recount differs: lines.tsv adds to {LR.get((r['destination_id'], r['cycle']))} for {r['destination_id']} {r['cycle']}, recipients.tsv says {r['dollars']}")
    L = {(r['destination_id'], r['cycle']): r for r in lad}
    for r in rec:
        l = L.get((r['destination_id'], r['cycle']))
        if l is None or (l['colour'], l['step']) != (r['colour'], r['step']):
            raise Stop(f"colour_ladder.tsv differs from recipients.tsv at {r['destination_id']} {r['cycle']}")
    RD = {(r['destination_id'], r['colour']) for r in rec}
    for r in big:
        if (r['destination_id'], r['colour']) not in RD:
            raise Stop(f"largest_lines.tsv rank {r['rank']}: {r['destination_id']}/{r['colour']} is in no row of recipients.tsv")
    return dict(T=T, B=B, get=get, cats=cats, steps=steps, real=real, cycles=cycles, rec=rec, ladder=L, lines=lines, notes=[])


# ---------------------------------------------------------------- formats: every printed amount is rounded DOWN (a floor)
def usd(x): return f'${D(x):,.2f}'


def usd0(x): return f'${D(x).quantize(D(1), ROUND_FLOOR):,}'


def usd_m(x):
    """Down to 0.1 million when a million or more, else down to the dollar."""
    x = D(x)
    if x >= D(1000000): return f'${(x / D(1000000)).quantize(D("0.1"), ROUND_FLOOR)} million'
    return usd0(x)


def usd_m_plus(x): return f'${(D(x) / D(1000000)).quantize(D("0.1"), ROUND_FLOOR)} million+'


def usd_head(x): return f'${(D(x) / D(1000000)).quantize(D(1), ROUND_FLOOR)} million'


def pct(n, d):
    """Share of the floor, rounded down to 0.1 percent."""
    if D(d) == 0: return '0%'
    v = (D(n) * 100 / D(d)).quantize(D('0.1'), ROUND_FLOOR)
    if v == 0 and D(n) > 0: return 'under 0.1%'
    return f'{v}%'


def cyc(y): return f'{int(y) - 1}-{y}'


MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def day(s):
    y, mo, d = s.split('-'); return f'{MONTHS[int(mo) - 1]} {int(d)}, {y}'


def dates_text(lo, hi): return day(lo) if lo == hi else f'{day(lo)} to {day(hi)}'


def cycles_text(ys):
    ys = sorted(set(ys))
    return ', '.join(cyc(y) for y in ys) if len(ys) <= 2 else f'{cyc(ys[0])} to {cyc(ys[-1])}'


SMALL = {'of', 'the', 'and', 'for', 'to', 'in', 'on', 'a', 'an', 'at', 'by', 'or'}
KEEP = {'PAC', 'PACS', 'LLC', 'USA', 'US', 'II', 'III', 'IV', 'DNC', 'DCCC', 'DSCC', 'DGA', 'DLCC', 'DAGA', 'SMP', 'HMP', 'FF', 'AFL-CIO',
        'NRCC', 'NRSC', 'RNC', 'GOP', 'ACT', 'MOVEON', 'AAPI', 'LCV', 'EMILY\'S', 'NAACP', 'PO', 'NV', 'NY', 'CA', 'TX', 'SFA', 'WI', 'PA'}


def title_case(s):
    s = re.sub(r'\s+', ' ', s.strip())
    if s != s.upper(): return s
    out = []
    for i, w in enumerate(s.split(' ')):
        core = re.sub(r'[^A-Z]', '', w)
        if w.rstrip(',.;:') in KEEP or (core and not re.search(r'[AEIOUY]', core)) or (len(core) == 2 and w.lower() not in SMALL):
            out.append(w)
        elif i > 0 and w.lower() in SMALL:
            out.append(w.lower())
        else:
            t = '-'.join(p[:1].upper() + p[1:].lower() for p in w.split('-'))
            t = re.sub(r"\b(O|D)'([a-z])", lambda m: m.group(1) + "'" + m.group(2).upper(), t)
            t = re.sub(r"'S\b", "'s", t)
            t = re.sub(r'^Mc([a-z])', lambda m: 'Mc' + m.group(1).upper(), t)
            out.append(t)
    return ' '.join(out)


# ---------------------------------------------------------------- source specs (re-evaluated by the ladder)
def S(t, col, agg='sum', **where): return {'t': t, 'col': col, 'agg': agg, 'where': {k: (v if isinstance(v, list) else [v]) for k, v in where.items()}}


BCC, REC, LIN = 'by_category_colour.tsv', 'recipients.tsv', 'lines.tsv'


def ev(spec, T):
    if 'num' in spec: return (ev(spec['num'], T), ev(spec['den'], T))
    rows = [r for r in T[spec['t']] if all(r.get(k) in v for k, v in spec['where'].items())]
    a = spec['agg']
    if a == 'sum': return sum((D(r[spec['col']]) for r in rows), D(0))
    if a == 'count': return len(rows)
    if a == 'count_distinct': return len({r[spec['col']] for r in rows})
    if a == 'first':
        if not rows: raise Stop(f'no row for {spec}')
        return rows[0][spec['col']]
    if a == 'min': return min(r[spec['col']] for r in rows)
    if a == 'max': return max(r[spec['col']] for r in rows)
    raise Stop(f'bad spec {spec}')


def describe(spec):
    if 'num' in spec: return describe(spec['num']) + ' / ' + describe(spec['den'])
    w = ';'.join(f"{k}={'|'.join(v)}" for k, v in spec['where'].items())
    return f"{spec['t']} | {w} | {spec['col']} ({spec['agg']})"


# ---------------------------------------------------------------- fonts and canvas
_F = {}


def font(weight, size, family='sans'):
    k = (family, weight, size)
    if k not in _F:
        f = ImageFont.truetype(str(FONTS / THEME[family][0]), size)
        axes = f.get_variation_axes(); vals = []
        for ax in axes:
            nm = ax['name'].decode() if isinstance(ax['name'], bytes) else ax['name']
            if nm.lower().startswith('weight'): vals.append(weight)
            elif nm.lower().startswith('optical'): vals.append(max(ax['minimum'], min(ax['maximum'], 32 if family == 'sans' else 72)))
            else: vals.append(ax['default'])
        f.set_variation_by_axes(vals)
        _F[k] = f
    return _F[k]


def tw(t, w, s, family='sans'): return font(w, s, family).getlength(t)


class Canvas:
    def __init__(self, pic, words, T):
        self.pic, self.words, self.T = pic, words, T
        self.items, self.elements, self.scales = [], [], {}

    def el(self, eid, kind, text, value=None, spec=None, fmt='text', parent=''):
        self.elements.append({'element': eid, 'picture': self.pic, 'kind': kind, 'text': text,
                              'value': '' if value is None else str(value), 'format': fmt, 'parent': parent,
                              'table': spec['t'] if spec and 't' in spec else ('ratio' if spec else ''),
                              'row': describe(spec) if spec else '', 'source': json.dumps(spec) if spec else ''})

    def fill(self, eid, key, vals):
        tmpl = self.words[key]; out = tmpl
        for name, (text, value, spec, fmt) in vals.items():
            if '{' + name + '}' not in tmpl: raise Stop(f'template {key} has no {{{name}}}')
            out = out.replace('{' + name + '}', text)
            kind = 'number' if fmt in ('usd', 'usd0', 'usd_m', 'usd_m_plus', 'usd_head', 'int', 'pct', 'cycle', 'date') else 'name'
            self.el(f'{eid}.{name}', kind, text, value, spec, fmt, parent=eid)
        if re.search(r'\{[a-z_]+\}', out): raise Stop(f'template {key} left a placeholder: {out}')
        self.el(eid, 'text', out, spec=None, fmt='template:' + key)
        return out

    def text(self, eid, t, x, y, size, weight=400, color=INK, width=None, align='left', lh=1.2, family='sans', spacing=0):
        lines = wrap(t, weight, size, width, family) if width else [t]
        f = font(weight, size, family)
        for i, ln in enumerate(lines):
            w = f.getlength(ln) + spacing * max(0, len(ln) - 1)
            xx = x - w if align == 'right' else (x - w / 2 if align == 'center' else x)
            self.items.append({'k': 'text', 'el': eid, 'x': xx, 'y': y + i * size * lh, 'w': w, 'h': size * 1.2, 'size': size,
                               'weight': weight, 'color': color, 'text': ln, 'family': family, 'spacing': spacing})
        return y + len(lines) * size * lh

    def runs(self, eid, runs, x, y, size, weight, width, lh=1.25):
        f = font(weight, size); cx, cy = x, y; sp = f.getlength(' ')
        for t, col in runs:
            for wd in t.split(' '):
                if not wd: continue
                w = f.getlength(wd)
                if cx > x and cx + w > x + width: cx, cy = x, cy + size * lh
                self.items.append({'k': 'text', 'el': eid, 'x': cx, 'y': cy, 'w': w, 'h': size * 1.2, 'size': size, 'weight': weight,
                                   'color': col, 'text': wd, 'family': 'sans', 'spacing': 0})
                cx += w + sp
        return cy + size * lh

    def box(self, eid, x, y, w, h, color, kind='box', **meta):
        self.items.append({'k': kind, 'el': eid, 'x': x, 'y': y, 'w': w, 'h': h, 'color': color, **meta})


def wrap(t, weight, size, width, family='sans'):
    f, out, cur = font(weight, size, family), [], ''
    for wd in t.split(' '):
        nxt = (cur + ' ' + wd).strip()
        if cur and f.getlength(nxt) > width: out.append(cur); cur = wd
        else: cur = nxt
    if cur: out.append(cur)
    return out


def split_bar(c, eid, x, y, h, parts, k, group, row_total):
    cx = x; ticks = []
    for col, v in parts:
        if v <= 0: continue
        L = float(v) * k
        if L < TICK: ticks.append((col, v)); continue
        c.box(f'{eid}.{col}', cx, y, L, h, COL[col], 'seg', group=group, value=str(v), colour=col, row=eid, row_total=str(row_total))
        cx += L
    for col, v in ticks:
        cx += 8
        c.box(f'{eid}.{col}', cx, y, TICK, h, COL[col], 'tick', group=group, value=str(v), colour=col, row=eid, row_total=str(row_total))
        cx += TICK
    return cx, [col for col, v in ticks]


def kicker(c, y, vals=None, page=None, key=None):
    s = c.fill(f'{c.pic}.kicker', key or f'{c.pic}.kicker', vals or {})
    c.text(f'{c.pic}.kicker', s, M, y, SM, 600, MUTED, spacing=4)
    if page:
        p = c.fill(f'{c.pic}.page', '2.page', {'page': (str(page[0]), page[0], None, 'int'), 'pages': (str(page[1]), page[1], None, 'int')})
        c.text(f'{c.pic}.page', p, W - M, y, SM, 600, MUTED, align='right')
    y += SM * 1.2 + 26
    c.box(f'{c.pic}.rule.kicker', M, y, W - 2 * M, 4, RULE, 'rule')
    return y + 60


def title(c, y, key, vals, color=INK):
    s = c.fill(f'{c.pic}.title1', key, vals)
    return c.text(f'{c.pic}.title1', s, M, y, TT, THEME['serif_weight'], color, width=W - 2 * M, lh=1.08, family='serif') + 30


def legend(c, y):
    x = M; sw = round(SM * 0.62)
    for col in COLOURS:
        s = c.fill(f'{c.pic}.legend.{col}', f'colour.{col}', {})
        w = sw + 18 + tw(s, 600, SM)
        if x > M and x + w > W - M: x, y = M, y + SM * 1.3
        c.box(f'{c.pic}.legend.{col}.sw', x, y + SM * 0.28, sw, sw, COL[col], 'swatch')
        c.text(f'{c.pic}.legend.{col}', s, x + sw + 18, y, SM, 600, TEXTCOL[col]); x += w + 60
    return y + SM * 1.3


def rule(c, eid, y): c.box(eid, M, y, W - 2 * M, 3, RULE, 'rule')


def foot(c, y, keys):
    y += 16; c.box(f'{c.pic}.rule.foot', M, y, W - 2 * M, 4, RULE, 'rule'); y += 34
    s = ' '.join(c.fill(f'{c.pic}.{k}', k, {}) for k in keys)
    y = c.text(f'{c.pic}.foot', s, M, y, SM, 400, MUTED, width=W - 2 * M, lh=1.25)
    return y + 60


def total_spec(col='ALL'): return S(BCC, 'dollars', category='ALL', colour=col, cycle='ALL')


def tick_parts(c, e, x, y, row, cols, specs, width):
    xx = x
    for col in cols:
        s = c.fill(f'{e}.part.{col}', 'row.part', {'usd': (usd0(row[col]), row[col], specs[col], 'usd0')})
        sw = round(SM * 0.6)
        if xx > x and xx + sw + 14 + tw(s, 600, SM) > x + width: xx, y = x, y + SM * 1.2
        c.box(f'{e}.part.{col}.sw', xx, y + SM * 0.28, sw, sw, COL[col], 'swatch')
        c.text(f'{e}.part.{col}', s, xx + sw + 14, y, SM, 600, TEXTCOL[col]); xx += sw + 14 + tw(s, 600, SM) + 44
    return y + SM * 1.2


# ---------------------------------------------------------------- card 1: the floor, by side and kind
def kinds(m):
    rows = {}
    for cat in m['real']:
        rk = m['cats'][cat]['row']
        r = rows.setdefault(rk, {'row': rk, 'name': m['cats'][cat]['row_name'], 'cats': [], 'col': {c: D(0) for c in COLOURS}, 'lines': 0})
        r['cats'].append(cat)
        for col in COLOURS:
            for cy in m['cycles']:
                ln, dl = m['get']((cat, col, cy)); r['col'][col] += dl; r['lines'] += ln
    out = [r for r in rows.values() if r['lines'] or any(r['col'].values())]
    for r in out: r['total'] = sum(r['col'].values(), D(0))
    return sorted(out, key=lambda r: (-r['total'], r['name']))


def pic_1(m, words):
    c = Canvas('1', words, m['T']); T = m['T']; y = 110
    tot = ev(total_spec(), T); hv = {col: ev(total_spec(col), T) for col in COLOURS}
    y = kicker(c, y)
    y = title(c, y, '1.title1', {'head_m': (usd_head(tot), tot, total_spec(), 'usd_head')})
    runs = []
    for col in COLOURS:
        sp = total_spec(col); pv = (pct(hv[col], tot), '', {'num': sp, 'den': total_spec()}, 'pct')
        if col == 'red': vals = {'red_usd': (usd0(hv[col]), hv[col], sp, 'usd0'), 'red_pct': pv}
        else: vals = {f'{col}_m': (usd_m(hv[col]), hv[col], sp, 'usd_m'), f'{col}_pct': pv}
        runs.append((c.fill(f'1.title2.{col}', f'1.title2.{col}', vals), TEXTCOL[col]))
    y = c.runs('1.title2', runs, M, y, SB, 600, W - 2 * M) + 50
    # the one large number, its accent bar and its label
    first, last = m['cycles'][0], m['cycles'][-1]
    cyc_all = S(BCC, 'cycle', 'min', category=['ALL'], colour=['ALL'], cycle=m['cycles'])
    s = c.fill('1.big.num', '1.big.num', {'floor_m': (usd_m_plus(tot), tot, total_spec(), 'usd_m_plus')})
    c.box('1.big.accent', M, y + 24, 14, BG * 0.92, ACC, 'box')
    c.text('1.big.num', s, M + 50, y - 10, BG, THEME['serif_weight'], INK, family='serif')
    nl = ev(S(LIN, 'line_key', 'count'), T)   # owner ruling round 3: every floor line, refunds netted
    s = c.fill('1.big.label', '1.big.label', {'lines': (f'{nl:,}', nl, S(LIN, 'line_key', 'count'), 'int'),
                                              'first_cycle': (cyc(first), first, cyc_all, 'cycle'),
                                              'last_cycle': (cyc(last), last, dict(cyc_all, agg='max'), 'cycle')})
    y += BG * 1.1
    y = c.text('1.big.label', s, M + 50, y, RW, 400, INK2, width=W - 2 * M - 50) + 34
    kT = (W - 2 * M - 3 * (TICK + 8)) / float(tot); c.scales['total'] = kT
    end, ticks = split_bar(c, '1.total.bar', M, y, 80, [(col, hv[col]) for col in COLOURS], kT, 'total', tot); y += 80
    y += 46; rule(c, '1.rule.rows', y); y += 30
    s = c.fill('1.rows.head', '1.rows.head', {}); y = c.text('1.rows.head', s, M, y, SM, 600, MUTED, width=W - 2 * M) + 30
    rows = kinds(m)
    BARMAX = 1000; k = BARMAX / float(rows[0]['total']); c.scales['kinds'] = k
    for r in rows:
        e = f"1.row.{r['row']}"
        specs = {col: S(BCC, 'dollars', category=r['cats'], colour=col, cycle=m['cycles']) for col in COLOURS}
        tspec = S(BCC, 'dollars', category=r['cats'], colour=COLOURS, cycle=m['cycles'])
        s = c.fill(e + '.usd', '1.row.usd', {'usd': (usd0(r['total']), r['total'], tspec, 'usd0')})
        uw = tw(s, 700, RW); c.text(e + '.usd', s, W - M, y, RW, 700, INK, align='right')
        nm = c.fill(e + '.name', '1.row.name', {'name': (r['name'], '', None, 'text')})
        c.text(e + '.name', nm, M, y, RW, 700, INK)
        lkey = '1.row.lines.own' if r['row'] == 'own_spending' else '1.row.lines'
        if r['lines'] == 1: lkey += '.one'
        s = c.fill(e + '.lines', lkey, {'lines': (f"{r['lines']:,}", r['lines'], S(BCC, 'lines', category=r['cats'], colour=COLOURS, cycle=m['cycles']), 'int')})
        lx = M + tw(nm, 700, RW) + 34
        c.text(e + '.lines', s, lx, y + (RW - SM) * 0.75, SM, 400, MUTED, width=W - M - uw - 50 - lx)
        y += RW * 1.2 + 4
        end, ticks = split_bar(c, e + '.bar', M, y, 46, [(col, r['col'][col]) for col in COLOURS], k, 'kinds', r['total'])
        present = [col for col in COLOURS if r['col'][col] > 0]
        shown = [col for col in present if col != 'blue'] if len(present) > 1 else []
        yb = y + 46
        px = M + BARMAX + 3 * (TICK + 8) + 50
        if shown: yb = max(yb, tick_parts(c, e, px, y + 23 - SM * 0.6, r['col'], shown, specs, W - M - px) - SM * 0.25)
        y = yb + 21
        rule(c, e + '.rule', y - 11)
    y = foot(c, y, ('1.foot.1', '1.foot.2', '1.foot.3'))
    return c, y


# ---------------------------------------------------------------- card 2: the largest recipients (two pages of ten)
def display_name(m, r):
    if r['category'] == 'own_spending': return m['cats']['own_spending']['row_name']
    return title_case(r['name'])


def same_recipient_key(r):
    """One recipient on the cards: a state committee id written with and without leading zeros (WI:0300054 and WI:300054, as BOTH
    counts write them) under the same normalised name is one recipient; nothing else is joined."""
    i = r['destination_id']
    mm = re.fullmatch(r'([A-Z]{2}):0*(\d+)', i)
    return f"{mm.group(1)}:{mm.group(2)}|{re.sub(r'[^A-Z0-9]', '', r['name'].upper())}" if mm else i


def by_destination(m):
    d = {}
    for r in m['rec']:
        x = d.setdefault(same_recipient_key(r), {'ids': [], 'rows': [], 'col': {c: D(0) for c in COLOURS}})
        if r['destination_id'] not in x['ids']: x['ids'].append(r['destination_id'])
        x['rows'].append(r); x['col'][r['colour']] += D(r['dollars'])
    for x in d.values(): x['ids'].sort(); x['id'] = '|'.join(x['ids'])
    for x in d.values():
        x['total'] = sum(x['col'].values(), D(0))
        x['name'] = display_name(m, max(x['rows'], key=lambda r: r['cycle']))
        x['cycles'] = sorted({r['cycle'] for r in x['rows']})
    return sorted(d.values(), key=lambda x: (-x['total'], x['name'].lower(), x['id']))


def kind_one(m, rows):
    ks = []
    for r in sorted(rows, key=lambda r: r['cycle']):
        k = 'Leadership PAC' if r.get('leadership_pac') == 'yes' else m['cats'][r['category']]['kind_one']
        if k not in ks: ks.append(k)
    return ' / '.join(ks)


def top_blocks(m, n_top=N_TOP, n_first=10):
    """The TRUE top N (owner ruling, round 3): a block never ends inside a tie. The top runs past N while the next recipient holds the
    same dollars as the last one; the first card runs past rank n_first the same way. Returns (top, end of the first block)."""
    dest = by_destination(m)
    def cut(n):
        n = min(n, len(dest))
        while n < len(dest) and dest[n]['total'] == dest[n - 1]['total']: n += 1
        return n
    n = cut(n_top); b1 = min(cut(n_first), n)
    return dest[:n], b1


def comp_rank(top, i):
    """Competition ranking: 1 + the number of recipients with more dollars (tied recipients share a rank)."""
    return 1 + sum(1 for x in top if x['total'] > top[i]['total'])


def pic_2(m, words, page):
    c = Canvas(f'2.{page}', words, m['T']); y = 110
    top, b1 = top_blocks(m)
    part = top[:b1] if page == 1 else top[b1:]
    if not part: return None
    off = 0 if page == 1 else b1
    lo, hi = comp_rank(top, off), comp_rank(top, off + len(part) - 1)
    top_sum = sum((x['total'] for x in top), D(0)); top_spec = S(REC, 'dollars', destination_id=[i for x in top for i in x['ids']])
    y = kicker(c, y, page=(page, 2), key='2.kicker')
    y = title(c, y, '2.title1', {'n_top': (str(len(top)), len(top), None, 'int'),
                                 'top_m': (usd_m(top_sum), top_sum, top_spec, 'usd_m')})
    s = c.fill(f'{c.pic}.sub', '2.sub', {'lo': (str(lo), lo, None, 'int'), 'hi': (str(hi), hi, None, 'int')})
    ntie = sum(1 for x in part if comp_rank(top, top.index(x)) == hi)
    if ntie > 1:
        s += ' ' + c.fill(f'{c.pic}.sub.tie', '2.sub.tie', {'n_tie': (str(ntie), ntie, None, 'int'), 'rank': (str(hi), hi, None, 'int')})
    y = c.text(f'{c.pic}.sub', s, M, y, SM, 400, INK2, width=W - 2 * M) + 20
    y = legend(c, y) + 30
    rule(c, f'{c.pic}.rule.rows', y); y += 40
    RK = round(tw('20.', 700, RW)) + 40
    BARMAX = 900; k = BARMAX / float(top[0]['total']); c.scales['names'] = k
    MX = M + RK + BARMAX + 3 * (TICK + 8) + 50
    for i, x in enumerate(part, off + 1):
        e = f'B.top.{i:02d}'; rnk = comp_rank(top, i - 1)
        c.el(e + '.id', 'name', x['id'], x['id'], S(REC, 'destination_id', 'first', destination_id=x['ids']), 'text')
        rk = f'{rnk}.'; c.el(e + '.rank', 'number', rk, rnk, None, 'int'); c.text(e + '.rank', rk, M, y, RW, 700, MUTED)
        s = c.fill(e + '.usd', '2.row.usd', {'usd': (usd0(x['total']), x['total'], S(REC, 'dollars', destination_id=x['ids']), 'usd0')})
        uw = tw(s, 700, RW); c.text(e + '.usd', s, W - M, y, RW, 700, INK, align='right')
        nm = c.fill(e + '.name', '2.row.name', {'name': (x['name'], x['name'], None, 'text')})
        gl = [g for g in m['T']['names_glossed.tsv'] if g['destination_id'] in x['ids'] and g['status'] == 'glossed']
        if gl:   # owner ruling round 2: a fuller or former name in grey after the filed name, only from a public record on file
            gs = c.fill(e + '.gloss', '2.row.gloss', {'gloss': (gl[0]['gloss_printed'], gl[0]['gloss_printed'],
                                                               S('names_glossed.tsv', 'gloss_printed', 'first', destination_id=gl[0]['destination_id'], status='glossed'), 'text')})
            c.text(e + '.gloss', gs, M + RK + tw(nm, 700, RW) + 22, y, RW, 400, MUTED)
        y = c.text(e + '.name', nm, M + RK, y, RW, 700, INK, width=W - 2 * M - RK - uw - 50) + 6
        split_bar(c, e + '.bar', M + RK, y + 8, 52, [(col, x['col'][col]) for col in COLOURS], k, 'names', x['total'])
        meta = c.fill(e + '.meta', '2.row.meta', {'kind': (kind_one(m, x['rows']), '', None, 'text'), 'cycles': (cycles_text(x['cycles']), '', None, 'text')})
        y3 = c.text(e + '.meta', meta, MX, y, SM, 400, MUTED, width=W - M - MX)
        y = max(y3, y + 66)
        present = [col for col in COLOURS if x['col'][col] > 0]
        if len(present) > 1:
            specs = {col: S(REC, 'dollars', destination_id=x['ids'], colour=col) for col in COLOURS}
            yy = tick_parts(c, e, M + RK, y + 2, x['col'], present, specs, MX - 40 - (M + RK))
            s = c.fill(e + '.split', '2.row.split', {}); y = max(yy, c.text(e + '.split', s, MX, y + 2, SM, 400, MUTED, width=W - M - MX))
        y += 30 if len(part) <= 10 else 14
        rule(c, e + '.rule', y - (15 if len(part) <= 10 else 7))
    y = foot(c, y, ('foot.short',))
    return c, y


# ---------------------------------------------------------------- card 3: every Republican-side recipient
def pic_3(m, words):
    c = Canvas('3', words, m['T']); T = m['T']; y = 110
    reds = {}
    for r in m['rec']:
        if r['colour'] != 'red': continue
        g = reds.setdefault(r['destination_id'], {'id': r['destination_id'], 'rows': [], 'sum': D(0)})
        g['rows'].append(r); g['sum'] += D(r['dollars'])
    for g in reds.values():
        g['name'] = display_name(m, max(g['rows'], key=lambda r: r['cycle']))
        ds = [l['date'] for l in m['lines'] if l['destination_id'] == g['id'] and l['colour'] == 'red']
        g['lo'], g['hi'] = min(ds), max(ds)
    rl = sorted(reds.values(), key=lambda g: (-g['sum'], g['name'].lower(), g['id']))
    red_sum = sum((g['sum'] for g in rl), D(0))
    y = kicker(c, y)
    y = title(c, y, '3.title1', {'n_red': (str(len(rl)), len(rl), S(REC, 'destination_id', 'count_distinct', colour='red'), 'int'),
                                 'red_usd': (usd0(red_sum), red_sum, S(REC, 'dollars', colour='red'), 'usd0')}, color=TEXTCOL['red'])
    s = c.fill('3.sub', '3.sub', {}); y = c.text('3.sub', s, M, y, SM, 400, INK2, width=W - 2 * M) + 30
    rule(c, '3.rule.rows', y); y += 34
    for i, g in enumerate(rl, 1):
        e = f'B.red.{i:02d}'
        c.el(e + '.id', 'name', g['id'], g['id'], S(REC, 'destination_id', 'first', destination_id=g['id'], colour='red'), 'text')
        s = c.fill(e + '.usd', '3.row.usd', {'usd': (usd0(g['sum']), g['sum'], S(REC, 'dollars', destination_id=g['id'], colour='red'), 'usd0')})
        uw = tw(s, 700, RW); c.text(e + '.usd', s, W - M, y, RW, 700, TEXTCOL['red'], align='right')
        nm = c.fill(e + '.name', '3.row.name', {'name': (g['name'], g['name'], None, 'text')})
        y = c.text(e + '.name', nm, M, y, RW, 700, INK, width=W - 2 * M - uw - 50)
        dspec_lo = S(LIN, 'date', 'min', destination_id=g['id'], colour='red'); dspec_hi = S(LIN, 'date', 'max', destination_id=g['id'], colour='red')
        c.el(e + '.date_lo', 'number', g['lo'], g['lo'], dspec_lo, 'date'); c.el(e + '.date_hi', 'number', g['hi'], g['hi'], dspec_hi, 'date')
        s = c.fill(e + '.meta', '3.row.meta', {'kind': (kind_one(m, g['rows']), '', None, 'text'), 'dates': (dates_text(g['lo'], g['hi']), '', None, 'text')})
        y = c.text(e + '.meta', s, M, y - 2, SM, 400, MUTED, width=W - 2 * M, lh=1.15) + 22
        rule(c, e + '.rule', y - 11)
    y = foot(c, y, ('foot.short',))
    return c, y


# ---------------------------------------------------------------- render
def draw(c, H, png, html):
    H = int(math.ceil(H))
    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
    for it in c.items:
        k = it['k']
        if k in ('box', 'seg', 'tick', 'rule', 'swatch'):
            d.rectangle([it['x'], it['y'], it['x'] + it['w'] - 1, it['y'] + it['h'] - 1], fill=it['color'])
        elif k == 'text':
            f = font(it['weight'], it['size'], it.get('family', 'sans'))
            if it.get('spacing'):
                x = it['x']
                for ch in it['text']:
                    d.text((x, it['y']), ch, font=f, fill=it['color']); x += f.getlength(ch) + it['spacing']
            else:
                d.text((it['x'], it['y']), it['text'], font=f, fill=it['color'])
    im.save(png, optimize=True)
    write_html(c, H, html, png.name)
    return H


def write_html(c, H, html, pngname):
    ff = ''.join(f'@font-face{{font-family:"Card {THEME[k][1]}";font-weight:100 900;src:url("../build/fonts/{THEME[k][0]}") format("woff2")}}' for k in ('serif', 'sans'))
    out = [f'<!doctype html><html><head><meta charset="utf-8"><title>{c.pic}</title><style>{ff}\nbody{{margin:0;background:{PAPER}}}'
           f'#card{{position:relative;width:{W}px;height:{H}px;background:{PAPER};font-family:"Card Inter",Inter,sans-serif;overflow:hidden}}'
           f'#card div{{position:absolute;white-space:nowrap;line-height:1.2}}</style></head><body><div id="card">']
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    for it in c.items:
        k = it['k']
        if k in ('box', 'seg', 'tick', 'rule', 'swatch'):
            out.append(f'<div data-el="{it["el"]}" style="left:{it["x"]:.1f}px;top:{it["y"]:.1f}px;width:{it["w"]:.1f}px;height:{it["h"]:.1f}px;background:{it["color"]}"></div>')
        elif k == 'text':
            fam = '"Card Newsreader",Newsreader,serif' if it.get('family') == 'serif' else '"Card Inter",Inter,sans-serif'
            ls = f';letter-spacing:{it["spacing"]}px' if it.get('spacing') else ''
            out.append(f'<div data-el="{it["el"]}" style="left:{it["x"]:.1f}px;top:{it["y"]:.1f}px;font-family:{fam};font-size:{it["size"]}px;font-weight:{it["weight"]};color:{it["color"]}{ls}">{esc(it["text"])}</div>')
    out.append(f'</div><!-- picture: {pngname} --></body></html>')
    Path(html).write_text('\n'.join(out), encoding='utf-8')
