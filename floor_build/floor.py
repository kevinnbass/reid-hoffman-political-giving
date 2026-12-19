"""FLOOR 1 of Reid Hoffman's political giving (R-334, ADDENDUM_6_AND_FLOOR_1): the gift lines BOTH frozen counts count, as the same
line, with the same amount to the cent and the same category. Reads only local frozen files; writes the floor tables.

Usage: python3 -I floor_build/floor.py --story <story dir> --out <floor_tables dir> [--plant-control <scratch dir>]

<story dir> holds count_A/with_states, count_B/with_states (each FROZEN.sha256 verified first), compare/reconcile_1 and rules_ruled.
Deterministic: the same inputs give the same bytes.
"""
import argparse, csv, hashlib, html, io, json, re, sys
from collections import defaultdict, Counter
from decimal import Decimal as D
from pathlib import Path

F1 = ['layer', 'category', 'colour', 'colour_step', 'counted', 'reason', 'filer_id', 'destination_id', 'destination_name', 'destination_type',
      'destination_designation', 'master_year', 'name_as_filed', 'city', 'state', 'zip5', 'employer_as_filed', 'occupation_as_filed',
      'identity_class', 'date', 'amount', 'transaction_type', 'memo_code', 'memo_text', 'other_id', 'file_number', 'image_number',
      'transaction_id', 'sub_id', 'cycle', 'line_key']
# Owner ruling, round 2 (2026-12-19): a floor carries no doubtful dollar. Lines both counts count that the owner takes out of the floor:
SHARED_OUT = {('state_CA', '2832723:1:581:A'): ('state_CA', '2674084:1:581:A', 'POSSIBLE_SECOND_REPORT_SHARED',
               'possible second report, shared by both counts',
               'owner ruling round 2: filing 2832723 amendment 1 re-files the period of filing 2674084 (David Chiu for City Attorney 2022, '
               '2022-03-11, 500.00, counted twice by both counts); the line of 2674084 stays in the floor')}
FEDERAL_LAYERS = {'fec_bulk', 'fec_bulk_pre2014', 'efile', 'fec_api', 'form5'}
COLOURS = ['blue', 'red', 'grey']


class Stop(Exception):
    pass


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_tsv(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def write_tsv(p, cols, rows):
    buf = io.StringIO()
    buf.write('\t'.join(cols) + '\n')
    for r in rows:
        buf.write('\t'.join(str(r.get(c, '')).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ') for c in cols) + '\n')
    Path(p).write_text(buf.getvalue(), encoding='utf-8')


def verify_frozen(d):
    fz = d / 'FROZEN.sha256'
    n = 0
    for line in fz.read_text(encoding='utf-8').splitlines():
        if not line.strip(): continue
        h, name = line.split(None, 1); name = name.strip().lstrip('*')
        if sha(d / name) != h: raise Stop(f'{d}/{name}: checksum differs from FROZEN.sha256')
        n += 1
    return n, sha(fz)


def norm(s): return re.sub(r'[^A-Z0-9]', '', html.unescape(s or '').upper())


def money(x): return f'{D(x):.2f}'


def cycle_of(r): return r['cycle']


# ---------------------------------------------------------------- the owner's party table (ruling 6.8)
def party_table(story):
    p = story / 'rules_ruled/states/STATE_CANDIDATE_PARTY.tsv'
    with open(p, encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, delimiter='\t'))
    head = rows[0]; out = []
    for i, r in enumerate(rows[1:], 2):
        d = dict(zip(head, r)); d['_line'] = i
        # parentheses removed first: a ';' inside a parenthesis (RI: "(agency row; the lake has no table)") is no list separator
        parts = [norm(x) for x in re.sub(r'\([^)]*\)', '', html.unescape(d['recipient_as_filed'])).split(';')]
        d['_parts'] = [x for x in parts if x]
        out.append(d)
    va = {}
    for d in out:
        if d['state'] != 'VA': continue
        m = re.search(r'(\d+): \{ "CommitteeCode": "([^"]+)", "CommitteeName": "([^"]+)"', d['line_quoted'].replace('""', '"'))
        if m: va[m.group(1)] = (m.group(2), m.group(3), d)
    return out, va, sha(p)


def va_twin_report(story, line):
    """The S6 twin of a va_cf_contribs row (same donor surname, date and amount and total to date, another report) in B's own extract."""
    p = story / 'count_B/inputs_states/va_cf_contribs.jsonl'
    if not p.exists(): return None, []
    rows = [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
    me = [r for r in rows if r.get('schedule_a_id') == line['line_key'].split(':', 1)[1]]
    if len(me) != 1: return None, []
    me = me[0]
    tw = [r for r in rows if r is not me and r.get('transaction_date') == me.get('transaction_date') and r.get('amount') == me.get('amount')
          and r.get('total_to_date') == me.get('total_to_date') and norm(r.get('last_or_company_name')) == norm(me.get('last_or_company_name'))]
    return me, tw


def owner_colour(story, a, b, ptab, va):
    """Ruling 6.8 applied by the floor builder itself. Returns (colour, rule text, party-table row used or '')."""
    st = a['layer'].split('_', 1)[1]
    name_used = a['destination_name'] or ''
    how = 'destination_name as filed'
    if a['layer'] == 'state_VA':
        rep = a['file_number'] or b['other_id']
        if rep in va:
            name_used = va[rep][1]; how = f'report {rep} -> {va[rep][0]} by the owner quote'
        else:
            me, tw = va_twin_report(story, a)
            hit = [t for t in tw if t.get('report_id') in va]
            if len(hit) == 1:
                rep2 = hit[0]['report_id']; name_used = va[rep2][1]
                how = f'report {rep} has no owner quote; its S6 twin (same date, amount, total to date) is in report {rep2} -> {va[rep2][0]} by the owner quote'
            else:
                return 'grey', f'GREY_NOT_SETTLED: VA report {rep} has no owner quote and no single S6 twin with one', ''
    n = norm(name_used)
    hits = [d for d in ptab if d['state'] == st and n and n in d['_parts']]
    if not hits:
        # owner ruling round 3: a party-table row also matches by the agency's filer id it prints (MA Lander: api.ocpf.us/filer/19588)
        fid = a['destination_id'].split(':', 1)[1] if ':' in a['destination_id'] else ''
        if re.fullmatch(r'\d+', fid):
            hits = [d for d in ptab if d['state'] == st and re.search(r'(?:filer/|FilerID=)' + fid + r'(?:\D|$)', d['address'])]
            if len(hits) == 1: how = f'by filer id {fid} (the agency filer id the party-table row prints in its address)'
    if len(hits) != 1:
        return 'grey', f'GREY_NOT_SETTLED: {len(hits)} rows of the party table match {name_used!r}', ''
    d = hits[0]
    col = {'Democratic': 'blue', 'Republican': 'red'}.get(d['owner_party'])
    row = f"STATE_CANDIDATE_PARTY.tsv line {d['_line']}: {d['state']} | {d['recipient_as_filed']} | owner_party {d['owner_party']}"
    if col is None:
        return 'grey', f'GREY_NOT_SETTLED: owner_party {d["owner_party"]!r} is no major party ({row})', row
    if col != b['colour']:
        return 'grey', f'GREY_NOT_SETTLED: own lookup gives {col}, B printed {b["colour"]} ({row})', row
    return col, f'OWNER_TABLE_6_8: {how}; {row}; equals the colour B printed', row


# ---------------------------------------------------------------- the join
def build(story, out):
    A_dir, B_dir = story / 'count_A/with_states', story / 'count_B/with_states'
    nA, fzA = verify_frozen(A_dir); nB, fzB = verify_frozen(B_dir)
    LA, LB = read_tsv(A_dir / 'lines.tsv'), read_tsv(B_dir / 'lines.tsv')
    rc = story / 'compare/reconcile_1'
    pairs = {(r['layer'], r['A_line_key']): r['B_line_key'] for r in read_tsv(rc / 'PAIRED_BY_SOURCE.tsv')}
    diffs = read_tsv(rc / 'DIFFERENCES.tsv')
    cause_A = defaultdict(list); cause_B = defaultdict(list)
    for r in diffs:
        if r['A_line_key']: cause_A[(r['layer'], r['A_line_key'])].append(r)
        if r['B_line_key']: cause_B[(r['layer'], r['B_line_key'])].append(r)
    ptab, va, ptab_sha = party_table(story)
    cA = [r for r in LA if r['counted'] == '1']; cB = [r for r in LB if r['counted'] == '1']
    for side, rows in (('A', cA), ('B', cB)):
        k = Counter((r['layer'], r['line_key']) for r in rows)
        if any(v > 1 for v in k.values()): raise Stop(f'count {side}: a counted line_key repeats; the join needs one counted row per key')
    Bk = {(r['layer'], r['line_key']): r for r in cB}
    recA = {(r['destination_id'], r['cycle']): r for r in read_tsv(A_dir / 'recipients.tsv')}
    recB = {(r['destination_id'], r['cycle']): r for r in read_tsv(B_dir / 'recipients.tsv')}
    floor, outside, usedB = [], [], set()
    for a in cA:
        kb = (a['layer'], pairs.get((a['layer'], a['line_key']), a['line_key']))
        b = Bk.get(kb)
        if b is not None: usedB.add(kb)
        if b is not None and D(a['amount']) == D(b['amount']) and a['category'] == b['category']:
            floor.append((a, b))
        else:
            outside.append(('A_counts_B_differs' if b is not None else 'A_only', a, b))
    for b in cB:
        kb = (b['layer'], b['line_key'])
        if kb not in usedB: outside.append(('B_only', None, b))
    # lines both count that the owner holds out of the floor (SHARED_OUT); each must have its kept twin in the floor
    keys = {(a['layer'], a['line_key']): (a, b) for a, b in floor}
    for k, (tl, tk, cause, words, why) in SHARED_OUT.items():
        if k not in keys or (tl, tk) not in keys: raise Stop(f'SHARED_OUT {k}: the line or its kept twin {tk} is not in the floor')
        a, b = keys[k]; ta, _ = keys[(tl, tk)]
        if (a['amount'], a['date'], a['destination_id']) != (ta['amount'], ta['date'], ta['destination_id']):
            raise Stop(f'SHARED_OUT {k}: not the same date, amount and recipient as {tk}')
        floor.remove((a, b)); outside.append(('both_count_held_out', a, b))
    # ---- floor lines
    flines = []
    for a, b in floor:
        r = {c: a[c] for c in F1}
        differing = [c for c in F1 if a[c] != b[c] and c not in ('colour', 'colour_step', 'line_key', 'destination_id', 'identity_class')]
        # line_key: ruling 6.1 (NJ: A's contrib_s key; AZ, MS: B's key; elsewhere both write the same key)
        if a['line_key'] != b['line_key']:
            r['line_key'] = a['line_key'] if a['layer'] == 'state_NJ' else b['line_key']
        # destination_id: ruling 6.9 (and 6.8's entity decoding for the name form)
        did, did_rule = a['destination_id'], ''
        if a['destination_id'] != b['destination_id']:
            if a['layer'] == 'state_VA' and b['destination_id'].startswith('VA:CC-'):
                did, did_rule = b['destination_id'], 'committee id from the owner-quoted report (6.8)'
            elif a['layer'] == 'state_VA':
                rep = a['file_number'] or b['other_id']
                did, did_rule = f'VA:report:{rep}', '6.9 unknown recipient <XX>:report:<report id> (report id as both lines carry it)'
            elif b['destination_id'].startswith(a['layer'].split('_')[1] + ':name:'):
                did, did_rule = f"{a['layer'].split('_')[1]}:name:{norm(a['destination_name'] or b['destination_name'])}", '6.9/6.8 name form, entities decoded'
            else:
                did, did_rule = b['destination_id'], 'B spelling (no rule found; check)'
        r['destination_id'] = did
        # identity_class: ruling 6.13 (probable_zip_only; an address never ties: B's label)
        if a['identity_class'] != b['identity_class']:
            r['identity_class'] = b['identity_class']
        # colour
        if a['colour'] == b['colour']:
            col, rule, prow = a['colour'], 'BOTH_AGREE', ''
            step = a['colour_step'] if a['colour_step'] == b['colour_step'] else f"A:{a['colour_step']};B:{b['colour_step']}"
        else:
            col, rule, prow = owner_colour(story, a, b, ptab, va)
            step = b['colour_step'] if col == b['colour'] else 'F5'
        if a['layer'] == 'state_VA' and a['destination_name'] == '' and b['destination_name']:
            r['destination_name'] = b['destination_name'] if did.startswith('VA:CC-') else ''
        r['colour'], r['colour_step'] = col, step
        r.update({'key_in_A': a['line_key'], 'key_in_B': b['line_key'], 'colour_in_A': a['colour'], 'colour_in_B': b['colour'],
                  'colour_rule': rule, 'destination_id_in_A': a['destination_id'], 'destination_id_in_B': b['destination_id'],
                  'destination_id_rule': did_rule, 'identity_class_in_A': a['identity_class'], 'identity_class_in_B': b['identity_class'],
                  'fields_read_differently': ','.join(differing),
                  'B_values_where_different': ' | '.join(f'{c}={b[c]}' for c in differing)})
        flines.append(r)
    # owner ruling round 2: a state id that differs only by leading zeros under the same name is one recipient (WI:0300054 = WI:300054)
    for r in flines: r['destination_id_before_join'] = r['destination_id']
    # owner ruling round 3: a name-form id (6.9) and a filer id of the same state are one recipient when the normalised names are equal
    # (RULES_RULED_STATES: two names are one organisation by the normalised name): PA:name:SHAPIROFORPENNSYLVANIA = PA:20160016
    byname = defaultdict(set)
    for r in flines:
        if r['layer'].startswith('state_') and ':name:' not in r['destination_id'] and r['destination_name']:
            byname[(r['destination_id'].split(':', 1)[0], norm(r['destination_name']))].add(r['destination_id'])
    for r in flines:
        mm = re.fullmatch(r'([A-Z]{2}):name:([A-Z0-9]+)', r['destination_id'])
        if mm and len(byname.get((mm.group(1), mm.group(2)), ())) == 1:
            new = next(iter(byname[(mm.group(1), mm.group(2))]))
            r['destination_id_rule'] = ((r['destination_id_rule'] + '; ') if r['destination_id_rule'] else '') + \
                f"{r['destination_id']} -> {new}: the same organisation by the normalised name (owner ruling, round 3)"
            r['destination_id'] = new
    zkey = defaultdict(set)
    for r in flines:
        mm = re.fullmatch(r'([A-Z]{2}):0*(\d+)', r['destination_id'])
        if mm: zkey[(mm.group(1), mm.group(2), norm(r['destination_name']))].add(r['destination_id'])
    for r in flines:
        mm = re.fullmatch(r'([A-Z]{2}):0*(\d+)', r['destination_id'])
        if mm and len(zkey[(mm.group(1), mm.group(2), norm(r['destination_name']))]) > 1:
            new = f'{mm.group(1)}:{mm.group(2)}'
            if new != r['destination_id']:
                r['destination_id_rule'] = ((r['destination_id_rule'] + '; ') if r['destination_id_rule'] else '') + \
                    f"{r['destination_id']} -> {new}: a state id that differs only by leading zeros under the same name is one recipient (owner ruling, round 2)"
                r['destination_id'] = new
    flines.sort(key=lambda r: (r['layer'], r['line_key']))
    # every recipient-cycle carries one colour
    rc_col = defaultdict(set)
    for r in flines: rc_col[(r['destination_id'], r['cycle'])].add(r['colour'])
    mixed = {k: v for k, v in rc_col.items() if len(v) > 1}
    if mixed: raise Stop(f'recipient-cycles with two colours in the floor: {list(mixed.items())[:3]}')
    # ---- recipients
    idmapA = defaultdict(set); idmapB = defaultdict(set)
    for r in flines:
        idmapA[(r['destination_id'], r['cycle'])].add(r['destination_id_in_A']); idmapB[(r['destination_id'], r['cycle'])].add(r['destination_id_in_B'])
    groups = defaultdict(list)
    for r in flines: groups[(r['destination_id'], r['cycle'])].append(r)
    recs = []
    for (did, cy), rows in sorted(groups.items()):
        ra = [recA.get((x, cy)) for x in sorted(idmapA[(did, cy)])]; rb = [recB.get((x, cy)) for x in sorted(idmapB[(did, cy)])]
        ra = [x for x in ra if x]; rb = [x for x in rb if x]
        na = {x['name'] for x in ra}; nb = {x['name'] for x in rb}
        if na == nb and len(na) == 1: name, nrule = next(iter(na)), 'both'
        elif len(nb) == 1 and (not na or na == {''}): name, nrule = next(iter(nb)), 'B (A wrote none)'
        elif len(na) == 1 and len(nb) == 1 and norm(next(iter(na))) == norm(next(iter(nb))): name, nrule = next(iter(na)), 'both (spacing or case differs)'
        else: name, nrule = (sorted(nb)[0] if nb else rows[0]['destination_name']), f'B (A wrote {sorted(na)})'
        cats = {x['category'] for x in rows}
        if len(cats) != 1: raise Stop(f'recipient {did} {cy} has two categories {cats}')
        steps = sorted({x['colour_step'] for x in rows})
        gift = [x for x in rows if D(x['amount']) > 0]; ref = [x for x in rows if D(x['amount']) < 0]
        def agree(col):
            va_ = {x.get(col, '') for x in ra}; vb_ = {x.get(col, '') for x in rb}
            if va_ == vb_ and len(va_) == 1: return next(iter(va_))
            return 'A:' + '|'.join(sorted(va_)) + ';B:' + '|'.join(sorted(vb_))
        recs.append({'destination_id': did, 'cycle': cy, 'name': name, 'category': next(iter(cats)), 'colour': rows[0]['colour'],
                     'step': steps[0] if len(steps) == 1 else ';'.join(steps), 'lines': len(gift),
                     'dollars': money(sum((D(x['amount']) for x in rows), D(0))), 'leadership_pac': agree('leadership_pac'),
                     'master_mark': agree('master_mark'), 'ie_lines_not_deduplicated': agree('ie_lines_not_deduplicated'),
                     'primary_only_words': agree('primary_only_words'), 'refund_lines': len(ref),
                     'refund_dollars': money(-sum((D(x['amount']) for x in ref), D(0))), 'name_rule': nrule,
                     'ids_in_A': '|'.join(sorted(idmapA[(did, cy)])), 'ids_in_B': '|'.join(sorted(idmapB[(did, cy)])),
                     'ids_joined': '|'.join(sorted({x['destination_id_before_join'] for x in rows}))})
    # ---- by_category_colour
    bcc = {}
    def add(cat, col, cy, r):
        k = (cat, col, cy); x = bcc.setdefault(k, [0, D(0), 0, D(0)])
        amt = D(r['amount'])
        if amt > 0: x[0] += 1
        else: x[2] += 1; x[3] += -amt
        x[1] += amt
    for r in flines:
        cats = [r['category'], 'ALL']
        if r['layer'] in FEDERAL_LAYERS: cats.append('ALL_FEDERAL')
        elif r['layer'].startswith('state_'): cats.append('ALL_STATES')
        elif r['layer'].startswith('local_'): cats.append('ALL_LOCAL')
        for cat in cats:
            for col in (r['colour'], 'ALL'):
                for cy in (r['cycle'], 'ALL'):
                    add(cat, col, cy, r)
    def ckey(k):
        cat, col, cy = k
        o = {'ALL': 2, 'ALL_FEDERAL': 1, 'ALL_STATES': 1, 'ALL_LOCAL': 1}.get(cat, 0)
        return (o, cat, (COLOURS + ['ALL']).index(col), cy == 'ALL', cy)
    bcc_rows = [{'category': k[0], 'colour': k[1], 'cycle': k[2], 'lines': v[0], 'dollars': money(v[1]), 'refund_lines': v[2],
                 'refund_dollars': money(v[3])} for k, v in sorted(bcc.items(), key=lambda kv: ckey(kv[0]))]
    # ---- colour ladder (one row per recipient and cycle, the colour and step recipients.tsv has, with what each count read)
    ladder = []
    for r in recs:
        rows = groups[(r['destination_id'], r['cycle'])]
        ladder.append({'destination_id': r['destination_id'], 'cycle': r['cycle'], 'colour': r['colour'], 'step': r['step'],
                       'colour_in_A': '|'.join(sorted({x['colour_in_A'] for x in rows})), 'colour_in_B': '|'.join(sorted({x['colour_in_B'] for x in rows})),
                       'colour_rule': ' || '.join(sorted({x['colour_rule'] for x in rows}))})
    # ---- largest lines (40 largest counted gift lines; ties by layer, line_key)
    gl = sorted([r for r in flines if D(r['amount']) > 0], key=lambda r: (-D(r['amount']), r['layer'], r['line_key']))[:40]
    LLC = ['rank', 'layer', 'line_key', 'date', 'amount', 'filer_id', 'destination_id', 'destination_name', 'category', 'colour', 'colour_step',
           'identity_class', 'reason', 'file_number', 'image_number']
    largest = [dict({c: r[c] for c in LLC[1:]}, rank=i) for i, r in enumerate(gl, 1)]
    # ---- not tied: rows both list as not tied (same layer, key as paired, amount)
    ntA, ntB = read_tsv(A_dir / 'not_tied.tsv'), read_tsv(B_dir / 'not_tied.tsv')
    ntBk = {(r['layer'], r['line_key'], money(r['amount'])): r for r in ntB}
    NTC = ['layer', 'line_key', 'filer_id', 'name_as_filed', 'city', 'state', 'zip5', 'employer_as_filed', 'occupation_as_filed', 'date', 'amount',
           'transaction_type', 'reason']
    nt = []
    for r in ntA:
        kb = (r['layer'], pairs.get((r['layer'], r['line_key']), r['line_key']), money(r['amount']))
        if kb in ntBk:
            x = {c: r[c] for c in NTC}; x['key_in_A'] = r['line_key']; x['key_in_B'] = kb[1]; x['reason_in_B'] = ntBk[kb]['reason']; nt.append(x)
    nt.sort(key=lambda r: (r['layer'], r['line_key']))
    # ---- outside the floor
    OC = ['where', 'layer', 'key_in_A', 'key_in_B', 'date', 'destination_name', 'A_counted', 'A_reason', 'A_category', 'A_amount', 'A_colour',
          'B_counted', 'B_reason', 'B_category', 'B_amount', 'B_colour', 'A_counts_dollars', 'B_counts_dollars', 'cause', 'cause_words', 'reading']
    LAk = {(r['layer'], r['line_key']): r for r in LA}
    pairsBA = {(l, b): a for (l, a), b in pairs.items()}
    LBall = defaultdict(list)
    for r in LB: LBall[(r['layer'], r['line_key'])].append(r)
    LAall = defaultdict(list)
    for r in LA: LAall[(r['layer'], r['line_key'])].append(r)
    orows = []
    for where, a, b in outside:
        if a is not None and b is None:
            kb = pairs.get((a['layer'], a['line_key']), a['line_key'])
            bs = LBall.get((a['layer'], kb), []); b2 = bs[0] if bs else None
        else: b2 = b
        if a is None:
            ka = pairsBA.get((b['layer'], b['line_key']), b['line_key'])
            as_ = LAall.get((b['layer'], ka), []); a2 = as_[0] if as_ else None
        else: a2 = a
        lay = (a2 or b2)['layer']
        ka = a2['line_key'] if a2 else ''; kb_ = b2['line_key'] if b2 else ''
        cs = cause_A.get((lay, ka), []) + [x for x in cause_B.get((lay, kb_), []) if x not in cause_A.get((lay, ka), [])]
        causes = sorted({x['cause'] for x in cs})
        orows.append({'where': where, 'layer': lay, 'key_in_A': ka, 'key_in_B': kb_, 'date': (a2 or b2)['date'],
                      'destination_name': (b2 or a2)['destination_name'] or (a2 or b2)['destination_name'],
                      'A_counted': a2['counted'] if a2 else 'no row', 'A_reason': a2['reason'] if a2 else '', 'A_category': a2['category'] if a2 else '',
                      'A_amount': money(a2['amount']) if a2 else '', 'A_colour': a2['colour'] if a2 else '',
                      'B_counted': b2['counted'] if b2 else 'no row', 'B_reason': b2['reason'] if b2 else '', 'B_category': b2['category'] if b2 else '',
                      'B_amount': money(b2['amount']) if b2 else '', 'B_colour': b2['colour'] if b2 else '',
                      'A_counts_dollars': money(a['amount']) if a is not None else '0.00', 'B_counts_dollars': money(b['amount']) if (b is not None and b['counted'] == '1' and (a is None or where in ('A_counts_B_differs', 'both_count_held_out'))) else '0.00',
                      'cause': ','.join(causes) or 'NOT_IN_DIFFERENCES', 'cause_words': ' / '.join(sorted({x['cause_words'] for x in cs})),
                      'reading': ' / '.join(sorted({x['reading'] for x in cs}))})
        if where == 'both_count_held_out':
            _, _, cz, wz, yz = SHARED_OUT[(lay, ka)]
            orows[-1].update({'cause': cz, 'cause_words': wz, 'reading': yz})
    orows.sort(key=lambda r: (r['cause'], r['layer'], r['key_in_A'] or r['key_in_B']))
    # ---- write
    out.mkdir(parents=True, exist_ok=True)
    LC = F1 + ['key_in_A', 'key_in_B', 'colour_in_A', 'colour_in_B', 'colour_rule', 'destination_id_in_A', 'destination_id_in_B', 'destination_id_rule',
               'identity_class_in_A', 'identity_class_in_B', 'fields_read_differently', 'B_values_where_different']
    write_tsv(out / 'lines.tsv', LC, flines)
    write_tsv(out / 'outside_the_floor.tsv', OC, orows)
    RC = ['destination_id', 'cycle', 'name', 'category', 'colour', 'step', 'lines', 'dollars', 'leadership_pac', 'master_mark', 'ie_lines_not_deduplicated',
          'primary_only_words', 'refund_lines', 'refund_dollars', 'name_rule', 'ids_in_A', 'ids_in_B', 'ids_joined']
    write_tsv(out / 'recipients.tsv', RC, recs)
    write_tsv(out / 'by_category_colour.tsv', ['category', 'colour', 'cycle', 'lines', 'dollars', 'refund_lines', 'refund_dollars'], bcc_rows)
    write_tsv(out / 'colour_ladder.tsv', ['destination_id', 'cycle', 'colour', 'step', 'colour_in_A', 'colour_in_B', 'colour_rule'], ladder)
    write_tsv(out / 'largest_lines.tsv', LLC, largest)
    write_tsv(out / 'not_tied.tsv', NTC + ['key_in_A', 'key_in_B', 'reason_in_B'], nt)
    tot = lambda rows, col='amount': sum((D(r[col]) for r in rows), D(0))
    A_tot, B_tot, F_tot = tot(cA), tot(cB), tot(flines)
    A_out = sum((D(r['A_counts_dollars']) for r in orows), D(0)); B_out = sum((D(r['B_counts_dollars']) for r in orows), D(0))
    inputs = {'count_A FROZEN.sha256': fzA, 'count_B FROZEN.sha256': fzB, 'files verified A': nA, 'files verified B': nB,
              'STATE_CANDIDATE_PARTY.tsv': ptab_sha, 'PAIRED_BY_SOURCE.tsv': sha(rc / 'PAIRED_BY_SOURCE.tsv'), 'DIFFERENCES.tsv': sha(rc / 'DIFFERENCES.tsv')}
    stats = dict(A_tot=A_tot, B_tot=B_tot, F_tot=F_tot, A_out=A_out, B_out=B_out, n_floor=len(flines), n_gift=sum(1 for r in flines if D(r['amount']) > 0),
                 nA=len(cA), nB=len(cB), orows=orows, flines=flines, recs=recs, bcc=bcc, inputs=inputs, nt=nt)
    names = ['lines.tsv', 'outside_the_floor.tsv', 'recipients.tsv', 'by_category_colour.tsv', 'colour_ladder.tsv', 'largest_lines.tsv', 'not_tied.tsv']
    if (out / 'names_glossed.tsv').exists(): names.append('names_glossed.tsv')
    (out / 'FROZEN.sha256').write_text(''.join(f'{sha(out / n)}  {n}\n' for n in names), encoding='utf-8')
    return stats


def tie(A_tot, A_out, F_tot, B_tot, B_out):
    return (A_tot - A_out == F_tot) and (B_tot - B_out == F_tot)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--story', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--stats-json', help='write the summary numbers here (for FLOOR_SUMMARY.md)')
    a = ap.parse_args()
    try:
        s = build(Path(a.story), Path(a.out))
    except Stop as e:
        print('STOP:', e); sys.exit(2)
    ok = tie(s['A_tot'], s['A_out'], s['F_tot'], s['B_tot'], s['B_out'])
    print(f"floor: {s['n_floor']} lines ({s['n_gift']} gift lines), {s['F_tot']:.2f}; A {s['A_tot']:.2f} - {s['A_out']:.2f}; B {s['B_tot']:.2f} - {s['B_out']:.2f}; tie {'OK' if ok else 'FAILS'}")
    if a.stats_json:
        Path(a.stats_json).write_text(json.dumps({k: (str(v) if isinstance(v, D) else v) for k, v in s.items() if k in ('A_tot', 'B_tot', 'F_tot', 'A_out', 'B_out', 'n_floor', 'n_gift', 'nA', 'nB', 'inputs')}, indent=1), encoding='utf-8')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
