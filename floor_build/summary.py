"""Writes FLOOR_SUMMARY.md from floor_tables/ and the two frozen counts, with the tie to both counts and a planted control.
Usage: python3 -I floor_build/summary.py --story <story dir> --tables <floor_tables> --out <FLOOR_SUMMARY.md> --work <scratch dir>"""
import argparse, csv, shutil, sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def m(x): return f'{D(x):,.2f}'


def floor_sum(p): return sum((D(r['amount']) for r in rd(p)), D(0))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--story', required=True); ap.add_argument('--tables', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--work', required=True); a = ap.parse_args()
    st, td, wk = Path(a.story), Path(a.tables), Path(a.work); wk.mkdir(parents=True, exist_ok=True)
    L = rd(td / 'lines.tsv'); O = rd(td / 'outside_the_floor.tsv'); bcc = rd(td / 'by_category_colour.tsv')
    cA = [r for r in rd(st / 'count_A/with_states/lines.tsv') if r['counted'] == '1']
    cB = [r for r in rd(st / 'count_B/with_states/lines.tsv') if r['counted'] == '1']
    At, Bt = sum((D(r['amount']) for r in cA), D(0)), sum((D(r['amount']) for r in cB), D(0))
    Ft = sum((D(r['amount']) for r in L), D(0))
    Ao = sum((D(r['A_counts_dollars']) for r in O), D(0)); Bo = sum((D(r['B_counts_dollars']) for r in O), D(0))
    nAo = sum(1 for r in O if D(r['A_counts_dollars']) != 0); nBo = sum(1 for r in O if D(r['B_counts_dollars']) != 0)
    diffs = rd(st / 'compare/reconcile_1/DIFFERENCES.tsv')
    rec_AmB = sum((D(r['A_minus_B_ALL']) for r in diffs), D(0))
    by_cause = defaultdict(lambda: [0, 0, D(0), D(0)])
    for r in O:
        x = by_cause[r['cause']]
        if D(r['A_counts_dollars']): x[0] += 1; x[2] += D(r['A_counts_dollars'])
        if D(r['B_counts_dollars']): x[1] += 1; x[3] += D(r['B_counts_dollars'])
    rc_cause = defaultdict(D)
    for r in diffs: rc_cause[r['cause']] += D(r['A_minus_B_ALL'])
    sh = [r for r in O if r['where'] == 'both_count_held_out']; shd = sum((D(r['A_counts_dollars']) for r in sh), D(0))
    ok = (At - Ao == Ft) and (Bt - Bo == Ft)
    # control: +1.00 on one floor line in a copy
    cp = wk / 'control_plus_one'; cp.mkdir(exist_ok=True)
    rows = (td / 'lines.tsv').read_text(encoding='utf-8').split('\n'); head = rows[0].split('\t'); j = head.index('amount')
    c = rows[1].split('\t'); planted_key = c[head.index('line_key')]; c[j] = f'{D(c[j]) + 1:.2f}'; rows[1] = '\t'.join(c)
    (cp / 'lines.tsv').write_text('\n'.join(rows), encoding='utf-8')
    Fc = floor_sum(cp / 'lines.tsv'); ok_c = (At - Ao == Fc) and (Bt - Bo == Fc)
    g = lambda cat, col='ALL', cy='ALL': next(((int(r['lines']), D(r['dollars']), int(r['refund_lines'])) for r in bcc if (r['category'], r['colour'], r['cycle']) == (cat, col, cy)), (0, D(0), 0))
    tot = g('ALL')[1]
    out = []
    w = out.append
    w('# FLOOR 1: Reid Hoffman\'s political giving that BOTH frozen counts carry (R-334; built from local frozen files only)')
    w('')
    w('The floor is the set of gift lines that both count_A/with_states and count_B/with_states count (counted 1), as the same line (same layer and line_key;')
    w('the 27 pairs of PAIRED_BY_SOURCE.tsv by their source row), with the same amount to the cent and the same category (ADDENDUM_6_AND_FLOOR_1).')
    w('')
    w(f'**Floor: {m(Ft)} in {len(L):,} lines ({g("ALL")[0]:,} gift lines above zero and {g("ALL")[2]} refund lines netted).**')
    w('')
    w('## The tie to both counts (to the cent)')
    w('```')
    w(f'A: {m(At)} (A counted lines, {len(cA):,}) - {m(Ao)} (A lines outside the floor, {nAo}: {m(Ao - shd)} in {nAo - len(sh)} lines A alone counts or reads differently + {m(shd)} in {len(sh)} line both count, held out) = {m(At - Ao)}')
    w(f'   floor: {m(Ft)} ({len(L):,} lines)')
    w(f'B: {m(Bt)} (B counted lines, {len(cB):,}) - {m(Bo)} (B lines outside the floor, {nBo}: {m(Bo - shd)} in {nBo - len(sh)} lines B alone counts or reads differently + {m(shd)} in {len(sh)} line both count, held out) = {m(Bt - Bo)}')
    for r in sh: w(f"   the line both count, held out: {r['layer']} {r['key_in_A']} {r['date']} {r['A_amount']} {r['destination_name']} ({r['cause_words']})")
    w('```')
    w(f'Tie: {"HOLDS" if ok else "FAILS"}.')
    w('')
    w('Each compared with the reconciler (compare/reconcile_1/FOR_THE_SUPERVISOR.md and DIFFERENCES.tsv):')
    w(f'- A total {m(At)}: the reconciler printed A 152,964,524.29: {"equal" if At == D("152964524.29") else "DIFFERS"}.')
    w(f'- B total {m(Bt)}: the reconciler printed B 151,155,924.29: {"equal" if Bt == D("151155924.29") else "DIFFERS"}.')
    w(f'- A outside minus B outside = {m(Ao - Bo)}; the A-minus-B column of DIFFERENCES.tsv sums to {m(rec_AmB)}: {"equal" if Ao - Bo == rec_AmB else "DIFFERS"}.')
    w(f'- The reconciler\'s total after its DRAFT rulings, 152,616,224.29, less the floor = {m(D("152616224.29") - Ft)}: K2 1,510,800.00 (B never wrote the NC rows),'
      f' K4 100,000.00 (DGA Victory Fund MN, now HELD OUT by the owner), K5 10,000.00 (VT, B only), the city tables after 6.6b 50,000.00 (HELD OUT), and K1 8,300.00'
      f' (both count the two ActBlue lines once, but in different categories, so they are outside the floor), and the shared line held out {m(shd)}'
      f' = {m(D("1510800") + D("100000") + D("10000") + D("50000") + D("8300") + shd)}.')
    w('')
    w('## Outside the floor, by cause (outside_the_floor.tsv; causes as DIFFERENCES.tsv names them)')
    w('| cause | A lines | A dollars | B lines | B dollars | A minus B | DIFFERENCES.tsv A minus B for the cause |')
    w('|---|---|---|---|---|---|---|')
    for k in sorted(by_cause):
        x = by_cause[k]
        w(f'| {k} | {x[0]} | {m(x[2])} | {x[1]} | {m(x[3])} | {m(x[2] - x[3])} | {m(rc_cause.get(k, D(0)))} |')
    w(f'| all | {nAo} | {m(Ao)} | {nBo} | {m(Bo)} | {m(Ao - Bo)} | {m(rec_AmB)} (all 13 causes; K7 to K13 move no dollar) |')
    w('')
    w('## By layer')
    w('| layer | gift lines | dollars (net) | share of the floor |')
    w('|---|---|---|---|')
    for cat, name in (('ALL_FEDERAL', 'federal (FEC bulk, e-filings, API, Form 5)'), ('irs_527', 'IRS Form 8872 (527 organizations)'), ('ALL_STATES', 'states'), ('ALL_LOCAL', 'city tables')):
        x = g(cat)
        w(f'| {name} | {x[0]:,} | {m(x[1])} | {(x[1] * 100 / tot).quantize(D("0.1"))}% |')
    w('')
    w('## By colour (side)')
    w('| colour | gift lines | dollars (net) | share |')
    w('|---|---|---|---|')
    for col in ('blue', 'red', 'grey'):
        x = g('ALL', col); w(f'| {col} | {x[0]:,} | {m(x[1])} | {(x[1] * 100 / tot).quantize(D("0.1"))}% |')
    w('')
    w('Colour rule (lines.tsv colour_rule): ' + '; '.join(f'{k} {v}' for k, v in sorted(
        {k: sum(1 for r in L if r['colour_rule'].split(':')[0] == k) for k in {r['colour_rule'].split(':')[0] for r in L}}.items())) + ' lines.')
    for r in L:
        if r['colour_rule'].startswith('GREY'): w(f"- {r['layer']} {r['date']} {r['amount']} {r['destination_name']}: {r['colour_rule']}")
    w('')
    w('## By category')
    w('| category | gift lines | dollars (net) | blue | red | grey |')
    w('|---|---|---|---|---|---|')
    cats = sorted({r['category'] for r in bcc if r['category'] not in ('ALL', 'ALL_FEDERAL', 'ALL_STATES', 'ALL_LOCAL')}, key=lambda c: -g(c)[1])
    for c_ in cats:
        x = g(c_); w(f'| {c_} | {x[0]:,} | {m(x[1])} | {m(g(c_, "blue")[1])} | {m(g(c_, "red")[1])} | {m(g(c_, "grey")[1])} |')
    w('')
    w('## By cycle')
    w('| cycle | gift lines | dollars (net) |')
    w('|---|---|---|')
    for cy in sorted({r['cycle'] for r in bcc if r['cycle'] != 'ALL'}):
        x = g('ALL', 'ALL', cy); w(f'| {int(cy) - 1}-{cy} | {x[0]:,} | {m(x[1])} |')
    w('')
    w('## Control')
    w(f'A copy of lines.tsv with +1.00 on one line ({planted_key}) sums to {m(Fc)}; A - outside = {m(At - Ao)}, B - outside = {m(Bt - Bo)}: tie {"HOLDS (CONTROL DID NOT FAIL)" if ok_c else "FAILS, as it must"}.')
    w('')
    w('## Rulings applied and points carried')
    w('- state_CA David Chiu for City Attorney 2022, 2022-03-11, 500.00, counted twice by both counts: owner ruling round 2 holds the line of filing 2832723'
      ' (amendment 1 re-files the period of 2674084) out of the floor (outside_the_floor.tsv, cause POSSIBLE_SECOND_REPORT_SHARED); 2674084:1:581:A stays.')
    w('- A state id that differs only by leading zeros under the same name is one recipient (owner ruling round 2): WI:0300054 is written WI:300054'
      ' (lines.tsv destination_id_rule names each line changed).')
    w('- 2 Massachusetts lines (Lander, Daniel, MA:19588, 2,000.00): blue in B, grey in A; blue here by owner ruling round 3: a party-table row matches by'
      ' name or by the agency filer id it prints (STATE_CANDIDATE_PARTY.tsv line 57, api.ocpf.us/filer/19588); colour_rule says "by filer id 19588".')
    w('- Shapiro for Pennsylvania: PA:name:SHAPIROFORPENNSYLVANIA (2 lines, 550,000.00) and PA:20160016 are one recipient by the normalised name'
      ' (owner ruling round 3); the floor writes PA:20160016; recipients.tsv names both ids in ids_joined.')
    w('- VA 2025-01-07 100,000.00, recipient in no file: destination_id VA:report:436643 (the report id both lines carry); B\'s id names report 430605. Grey either way.')
    Path(a.out).write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'summary: tie {"HOLDS" if ok else "FAILS"}; control {"failed as it must" if not ok_c else "DID NOT FAIL"}')
    sys.exit(0 if ok and not ok_c else 1)


if __name__ == '__main__':
    main()
