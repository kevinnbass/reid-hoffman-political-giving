"""names_glossed.tsv: a fuller or former name for each of the 20 largest recipients whose filed name is an abbreviation, ONLY where a
public record on file gives one (the FEC committee master tables in the lake: fec_committee_master_2020 to _2026 and fec_cm_split).
Reads the lake read-only through lake-psql; the card build reads only the TSV this writes.
Usage: python3 -I floor_build/glosses.py --out <floor_tables>/names_glossed.tsv"""
import argparse, datetime, subprocess, sys

# the filed names among the 20 largest recipients of the floor that are abbreviations (owner's list of round 2, plus AB PAC and DSCC)
ABBREV = {'C00495028': 'HMP', 'C00484642': 'SMP', 'C00669259': 'FF PAC', 'C00492140': 'AB PAC', 'C00042366': 'DSCC'}
TABLES = ['fec_committee_master_2020', 'fec_committee_master_2022', 'fec_committee_master_2024', 'fec_committee_master_2026', 'fec_cm_split']


def title(s):
    small = {'of', 'the', 'and', 'for', 'to', 'in', 'on', 'a', 'an', 'at', 'by', 'or'}
    keep = {'PAC', 'USA', 'US'}
    return ' '.join(w if w in keep else (w.lower() if i and w.lower() in small else w[:1] + w[1:].lower()) for i, w in enumerate(s.split()))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    ids = ','.join(f"'{i}'" for i in ABBREV)
    sql = ' union all '.join(f"select '{t}', cmte_id, cmte_nm from lake.{t} where cmte_id in ({ids})" for t in TABLES)
    r = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', f'select distinct * from ({sql}) x order by 2, 1, 3'], capture_output=True, text=True, timeout=600)
    if r.returncode != 0: print('STOP: lake-psql failed:', r.stderr.strip()[:300]); sys.exit(2)
    seen = {}
    for line in r.stdout.splitlines():
        t, cid, nm = line.split('\t'); seen.setdefault(cid, []).append((t, nm.strip()))
    when = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
    cols = ['destination_id', 'name_as_filed', 'status', 'gloss_as_filed', 'gloss_printed', 'source_table', 'source_rows', 'read_utc']
    out = ['\t'.join(cols)]
    for cid, filed in sorted(ABBREV.items()):
        rows = seen.get(cid, [])
        other = sorted({nm for t, nm in rows if nm and nm != filed})
        if len(other) == 1:
            g = other[0]; tabs = sorted({t for t, nm in rows if nm == g})
            out.append('\t'.join([cid, filed, 'glossed', g, title(g), 'lake.' + ' and lake.'.join(tabs),
                                  f'cmte_id {cid}, cmte_nm {g} (and cmte_nm {filed} in ' + ', '.join(sorted({t for t, nm in rows if nm == filed})) + ')', when]))
        else:
            out.append('\t'.join([cid, filed, 'not_glossed' if not other else 'two_names_not_glossed', '', '', ' '.join('lake.' + t for t in TABLES),
                                  f"cmte_id {cid}: names found {sorted({nm for t, nm in rows}) or 'none'}", when]))
    with open(a.out, 'w', encoding='utf-8') as f: f.write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
