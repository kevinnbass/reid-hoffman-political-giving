"""texts/FACTS_FOR_THE_TEXTS.md and texts/NOTES_DRAFT.md from the floor tables: plain sentences, exact figures, each with its table cell.
Usage: python3 -I floor_build/facts.py --tables <floor_tables> --build <build dir> --out <texts dir>"""
import argparse, csv
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def m(x): return f'${D(x):,.2f}'


def cyc(y): return f'{int(y) - 1}-{y}'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tables', required=True); ap.add_argument('--build', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); td, bd, out = Path(a.tables), Path(a.build), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    bcc = rd(td / 'by_category_colour.tsv'); rec = rd(td / 'recipients.tsv'); L = rd(td / 'lines.tsv'); big = rd(td / 'largest_lines.tsv')
    O = rd(td / 'outside_the_floor.tsv'); gl = {r['destination_id']: r for r in rd(td / 'names_glossed.tsv') if r['status'] == 'glossed'}
    cats = {r['category']: r for r in rd(bd / 'categories.tsv')}
    g = lambda cat, col='ALL', cy='ALL': next(((int(r['lines']), D(r['dollars']), int(r['refund_lines'])) for r in bcc if (r['category'], r['colour'], r['cycle']) == (cat, col, cy)), (0, D(0), 0))
    tot = g('ALL')[1]; cycles = sorted({r['cycle'] for r in bcc if r['cycle'] != 'ALL'})
    sh = lambda x: f'{(D(x) * 100 / tot).quantize(D("0.01"))}%'
    side = {'blue': 'Democratic side (blue)', 'red': 'Republican side (red)', 'grey': 'no party side (grey)'}
    w = []; p = w.append
    p('# Facts for the texts: Reid Hoffman\'s political giving, the floor (R-334, floor round 1)')
    p('')
    p('Every figure is from the floor tables (floor_tables/): gift lines that both independent counts of the public filings count the same way.')
    p('Each fact names its table cell as table | rows | column. Figures are exact (to the cent); the cards print them rounded down.')
    p('')
    p('## The floor')
    x = g('ALL')
    p(f'- The floor is {m(x[1])}. (by_category_colour.tsv | category=ALL, colour=ALL, cycle=ALL | dollars)')
    p(f'- It is made of {len(L):,} lines of public filings: {x[0]:,} lines above zero and {x[2]} refund lines netted against them. (lines.tsv, row count; by_category_colour.tsv ALL/ALL/ALL | lines, refund_lines)')
    p(f'- Of the {x[0]:,} lines above zero, {g("own_spending")[0]} are his own independent spending (FEC Form 5), {m(g("own_spending")[1])}; the rest are gifts. (by_category_colour.tsv | own_spending/ALL/ALL)')
    p(f'- The lines run from election cycle {cyc(cycles[0])} to {cyc(cycles[-1])}. (by_category_colour.tsv | category=ALL, colour=ALL | cycle, first and last)')
    p('')
    p('## By side')
    nrec = defaultdict(set)
    for r in rec: nrec[r['colour']].add(r['destination_id'])
    for col in ('blue', 'red', 'grey'):
        y = g('ALL', col)
        p(f'- {side[col]}: {m(y[1])}, {sh(y[1])} of the floor, in {y[0]:,} lines, to {len(nrec[col]):,} recipients. (by_category_colour.tsv | ALL/{col}/ALL | dollars, lines; recipients.tsv | colour={col} | distinct destination_id)')
    p('- "Side" follows the rules: a candidate or party committee by its party; any other committee by the side of 90% or more of its own spending in the cycle; state committees by the party the state prints or the state party table. Otherwise no party side.')
    p('')
    p('## By kind of recipient (the rows of card 1)')
    rows = defaultdict(lambda: [0, D(0), []])
    for c in {r['category'] for r in bcc if r['category'] in cats}:
        k = cats[c]['row_name']; y = g(c); rows[k][0] += y[0]; rows[k][1] += y[1]; rows[k][2].append(c)
    for k, (n, d, cs) in sorted(rows.items(), key=lambda kv: -kv[1][1]):
        unit = 'spending lines' if k.startswith("Hoffman's own") else 'gift lines'
        p(f'- {k}: {m(d)} in {n:,} {unit}. (by_category_colour.tsv | category={"|".join(sorted(cs))}, colour=ALL, cycle=ALL | dollars, lines)')
    p('')
    p('## The ten largest recipients (gifts summed over every cycle)')
    by = {}
    for r in rec:
        x = by.setdefault(r['destination_id'], {'rows': [], 'sum': D(0)}); x['rows'].append(r); x['sum'] += D(r['dollars'])
    top = sorted(by.items(), key=lambda kv: (-kv[1]['sum'], kv[0]))[:10]
    for i, (did, x) in enumerate(top, 1):
        last = max(x['rows'], key=lambda r: r['cycle'])
        nm = last['name'] + (f' ({gl[did]["gloss_as_filed"]}, the name in {gl[did]["source_table"]})' if did in gl else '')
        cols = sorted({r['colour'] for r in x['rows']}); kinds = sorted({cats[r['category']]['kind_one'] for r in x['rows']})
        cys = ', '.join(cyc(r['cycle']) for r in sorted(x['rows'], key=lambda r: r['cycle']))
        p(f'{i}. {nm}: {m(x["sum"])}; side {", ".join(side[c] for c in cols)}; {" / ".join(kinds)}; cycles {cys}. (recipients.tsv | destination_id={did} | dollars, summed)')
    p('')
    p('## Every Republican-side recipient')
    reds = defaultdict(lambda: [D(0), [], ''])
    for r in rec:
        if r['colour'] == 'red': reds[r['destination_id']][0] += D(r['dollars']); reds[r['destination_id']][2] = r['name']
    for l in L:
        if l['colour'] == 'red': reds[l['destination_id']][1].append(l['date'])
    for did, (d, ds, nm) in sorted(reds.items(), key=lambda kv: (-kv[1][0], kv[0])):
        p(f'- {nm}: {m(d)}, dated {", ".join(sorted(set(ds)))}. (recipients.tsv | destination_id={did}, colour=red | dollars; lines.tsv | dates)')
    p(f'- Together: {m(sum((v[0] for v in reds.values()), D(0)))} to {len(reds)} recipients. (recipients.tsv | colour=red | dollars, distinct destination_id)')
    p('')
    b = big[0]
    p('## The largest single line')
    p(f'- {b["date"]}, {b["destination_name"]}, {m(b["amount"])} ({b["layer"]}, {side[b["colour"]]}). (largest_lines.tsv | rank=1 | date, destination_name, amount)')
    p('')
    p('## Dollars by election cycle')
    for cy in cycles:
        y = g('ALL', 'ALL', cy); p(f'- {cyc(cy)}: {m(y[1])} in {y[0]:,} line{"s" if y[0] != 1 else ""}. (by_category_colour.tsv | ALL/ALL/{cy} | dollars, lines)')
    p('')
    p('## The largest recipients with no party side (grey)')
    greys = defaultdict(lambda: [D(0), ''])
    for r in rec:
        if r['colour'] == 'grey': greys[r['destination_id']][0] += D(r['dollars']); greys[r['destination_id']][1] = r['name']
    for did, (d, nm) in sorted(greys.items(), key=lambda kv: (-kv[1][0], kv[0]))[:8]:
        p(f'- {nm}: {m(d)}. (recipients.tsv | destination_id={did}, colour=grey | dollars)')
    p('')
    p('## Outside the floor')
    Ao = sum((D(r['A_counts_dollars']) for r in O), D(0)); Bo = sum((D(r['B_counts_dollars']) for r in O), D(0))
    p(f'- {len(O)} lines are outside the floor: one count counts them and the other does not, or the two read them with another amount or kind, or both count a possible second report (one line, $500.00); they come to {m(Ao)} in the first count and {m(Bo)} in the second, so the true total is higher than the floor. (outside_the_floor.tsv | A_counts_dollars, B_counts_dollars)')
    (out / 'FACTS_FOR_THE_TEXTS.md').write_text('\n'.join(w) + '\n', encoding='utf-8')
    n = ['# Notes for the drafter (not for the cards)', '',
         'The colour step of each Republican-side recipient, as the tables hold it (recipients.tsv, column step); the cards no longer print these tags.']
    for r in sorted((r for r in rec if r['colour'] == 'red'), key=lambda r: -D(r['dollars'])):
        tag = {'F3b_primary_only': 'red by its spending in primaries only ("primary only")', 'F4_by_name': 'red by the party in its name ("by name")'}.get(r['step'], '')
        n.append(f"- {r['name']} ({cyc(r['cycle'])}): step {r['step']}" + (f'; {tag}' if tag else ''))
    n += ['', 'Names left as filed because no record on file gives a fuller name (names_glossed.tsv, status not_glossed): ' +
          ', '.join(r['name_as_filed'] for r in rd(td / 'names_glossed.tsv') if r['status'] != 'glossed') + '.']
    (out / 'NOTES_DRAFT.md').write_text('\n'.join(n) + '\n', encoding='utf-8')
    print('facts: written')


if __name__ == '__main__':
    main()
