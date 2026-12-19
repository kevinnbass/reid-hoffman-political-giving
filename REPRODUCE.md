# Reproduce the cards

From this folder, with Python 3 and Pillow:

    python3 -I build/rebuild.py --table-dir floor_tables --frozen floor_tables/FROZEN.sha256

It verifies every checksum in floor_tables/FROZEN.sha256, recounts every number from the tables (the floor lines add to the floor and to
every recipient; recipients add to by_category_colour; categories add to the totals), stops on any difference, and draws into cards/:
the four pictures (3000 px wide, at most 1.25 times as tall), their .html twins, elements.tsv, layout/ and views/ at 1200, 430 and 390 px. The same tables give the
same pictures byte for byte.

The floor tables themselves come from the two frozen counts (not in this folder) with

    python3 -I floor_build/floor.py --story <folder holding count_A/with_states, count_B/with_states, compare/reconcile_1, rules_ruled> --out floor_tables
    python3 -I floor_build/glosses.py --out floor_tables/names_glossed.tsv      (reads the FEC committee master tables of a PostgreSQL copy, read-only)
    python3 -I floor_build/floor.py --story <same folder> --out floor_tables       (again, so FROZEN.sha256 lists names_glossed.tsv)
    python3 -I floor_build/summary.py --story <same folder> --tables floor_tables --out floor_tables/FLOOR_SUMMARY.md --work <scratch folder>

Check this folder: `sha256sum -c MANIFEST.sha256`.
