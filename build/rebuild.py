"""ONE rebuild command for the R-334 FLOOR cards (Reid Hoffman's political giving that both counts carry; blue, red, grey).

Usage: python3 -I build/rebuild.py --table-dir <floor_tables> --frozen <floor_tables>/FROZEN.sha256 [--out <dir>] [--owner-totals <file>] [--no-draw]

Reads the floor tables (READ_THIS_FORMAT_1 columns): by_category_colour.tsv, recipients.tsv, largest_lines.tsv, colour_ladder.tsv,
lines.tsv. Verifies every checksum of --frozen, recounts every drawn number and cross-checks the tables, then draws card 1
(total by kind), card 2 (largest recipients, two pages of ten) and card 3 (every Republican-side recipient), a positioned .html beside
each, a layout record per card (layout/), elements.tsv and the views at 1200, 430 and 390 px (views/). Exit 2 and nothing drawn when a
checksum, a column, a category, a colour step or a recount differs. Changed from design_round1/build/rebuild.py (kept beside it as
rebuild_design_round1.py): no stand-in, no design mark, three cards. --owner-totals (optional; columns category, colour, lines,
dollars) must equal the recount where given. --out defaults to the round folder (the parent of build/).
"""
import argparse, json, sys
from decimal import Decimal as D
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card  # noqa: E402

BUILD = Path(__file__).resolve().parent
CARDS = [('1', 'card_1_total_by_kind'), ('2.1', 'card_2_largest_recipients'), ('2.2', 'card_2b_largest_recipients_ranks_11_to_20'),
         ('3', 'card_3_every_republican_side_recipient')]


def check_owner_totals(m, path):
    head, rows = card.tsv(path)
    for c in ('category', 'colour', 'lines', 'dollars'):
        if c not in head: raise card.Stop(f'--owner-totals lacks column {c}')
    for r in rows:
        mine = m['B'].get((r['category'], r['colour'], 'ALL'))
        if mine is None or mine[0] != int(r['lines']) or mine[1] != D(r['dollars']):
            raise card.Stop(f"recount differs from the owner's totals: {r['category']}/{r['colour']}: table {mine}, owner {r['lines']} {r['dollars']}")


def views(png, vdir):
    im = Image.open(png)
    for w in (1200, 430, 390):
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(vdir / f'{png.stem}_{w}.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--table-dir', required=True); ap.add_argument('--frozen', required=True); ap.add_argument('--owner-totals')
    ap.add_argument('--no-draw', action='store_true', help='verify and recount only; draw nothing (used by the ladder)')
    ap.add_argument('--out', default=str(BUILD.parent))
    a = ap.parse_args()
    try:
        T = card.load(a.table_dir, a.frozen)
        m = card.model(T)
        if a.owner_totals: check_owner_totals(m, a.owner_totals)
        if a.no_draw: print('rebuild: checks passed; nothing drawn (--no-draw)'); return
        _, wr = card.tsv(BUILD / 'words.tsv'); words = {r['key']: r['template'] for r in wr}
        out = Path(a.out); (out / 'cards' / 'views').mkdir(parents=True, exist_ok=True); (out / 'cards' / 'layout').mkdir(exist_ok=True)
        built = [card.pic_1(m, words), card.pic_2(m, words, 1), card.pic_2(m, words, 2), card.pic_3(m, words)]
    except card.Stop as e:
        print('STOP:', e); sys.exit(2)
    cd = out / 'cards'
    els, summary = [], []
    for (L, name), b in zip(CARDS, built):
        if b is None: continue
        c, H = b
        if H > card.MAXH: print(f'STOP: {name} would be {H:.0f} px tall at {card.W} wide (over 1.25 times)'); sys.exit(2)
        png = cd / f'{name}.png'
        H = card.draw(c, H, png, png.with_suffix('.html'))
        (cd / 'layout' / f'{name}.json').write_text(json.dumps({'picture': L, 'file': png.name, 'W': card.W, 'H': H, 'scales': c.scales, 'items': c.items},
                                                               default=str), encoding='utf-8')
        els += c.elements; views(png, cd / 'views'); summary.append(f'{png.name} {card.W}x{H}')
    cols = ['element', 'picture', 'kind', 'text', 'value', 'format', 'parent', 'table', 'row', 'source']
    with open(cd / 'elements.tsv', 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(cols) + '\n')
        for e in els: f.write('\t'.join(str(e[k]).replace('\t', ' ').replace('\n', ' ') for k in cols) + '\n')
    with open(cd / 'build_record.tsv', 'w', encoding='utf-8') as f:
        f.write('key\tvalue\n')
        f.write(f'table_dir\t{Path(a.table_dir).resolve()}\nfrozen\t{Path(a.frozen).resolve()}\nfrozen_sha256\t{card.sha(a.frozen)}\n')
        for n in card.REQUIRED: f.write(f'sha256 {n}\t{card.sha(Path(a.table_dir) / n)}\n')
    print('rebuild: drew', '; '.join(summary)); print(f'rebuild: {len(els)} elements')


if __name__ == '__main__':
    main()
