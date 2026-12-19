# What the floor leaves out, and why

The cards show only gift lines that both independent counts carry the same way. Everything else is left out until it is ruled, so the
true total is higher than every number on the cards. The 29 lines left out are in outside_the_floor.tsv, each with both counts' readings.

## Lines outside the floor, by cause (outside_the_floor.tsv, column cause)
- K2, North Carolina, 5 lines, 1,510,800.00 (first count only): three 500,000.00 gifts to the North Carolina Democratic Party's state account
  (2018) and two 5,400.00 gifts to Cooper for North Carolina (2020). The second count's program never read that state table.
- K3, Fair Fight, Georgia, 2 lines, 500,000.00 (first count only): two state-filed lines with the same dates and amounts as federal lines to
  Fair Fight that both counts already carry. One count counted them as more gifts, the other as copies of the federal lines. Not settled.
- K1, two ActBlue lines of 2024 (3,300.00 and 5,000.00) earmarked for other committees: both counts carry the money once, but under different
  kinds of recipient, and the first count also counted the earmarked copies at the destinations (4 lines in the first count, 16,600.00;
  2 in the second, 8,300.00).
- K4, DGA Victory Fund, Minnesota, 2026-10-13, 100,000.00 (second count only): held out until an IRS report covering October 2026 can be read.
- K5, Vermont Democratic Party, 2016-06-03, 10,000.00 (second count only): the city is filed in a second field.
- K6, the San Francisco, Los Angeles and Oakland city tables, 15 lines, 100,500.00 (second count only): held out until the field map for those
  tables exists. Three of those lines repeat California state lines (50,500.00).
- POSSIBLE_SECOND_REPORT_SHARED, 1 line, 500.00 (both counts): David Chiu for City Attorney 2022, 2022-03-11, 500.00 stands in two California
  filings, and filing 2832723 amendment 1 re-files the period of filing 2674084. Both counts counted it twice. A floor carries no doubtful
  dollar, so the line of 2832723 is outside the floor; the line of 2674084 stays in it.

## Rules applied inside the floor
- One recipient, one id: a state committee id that differs only by leading zeros under the same name is one recipient. The Democratic Party
  of Wisconsin is filed as WI:0300054 and WI:300054; the floor writes WI:300054 (lines.tsv, column destination_id_rule, names each line).
- One recipient, one name: a state id written by name (where the state's id field is not a recipient id) and a filer id of the same state
  are one recipient when the normalised names are equal. Shapiro for Pennsylvania is written PA:name:SHAPIROFORPENNSYLVANIA on two lines
  (2021-12-02, 50,000.00; 2022-08-17, 500,000.00) and PA:20160016 on the others; the 2021 line carries filer id 20160016 itself. The floor
  writes PA:20160016 (recipients.tsv, column ids_joined, names both ids), 2,150,000.00 in all.
- Two Massachusetts gifts to Daniel Lander (MA:19588, 2,000.00) are blue: the two counts gave them different colours; the state party table's
  row for "Lander Committee" names the candidate Daniel Lander, Democratic, at the agency's filer address with the same filer id, 19588. A
  party-table row matches a line by name or by the agency filer id it prints (lines.tsv, column colour_rule: "by filer id 19588").
- What "side" means, in the rules' own words: "A candidate committee (type H, S, P) or a party committee (X, Y): the party its cycle's master
  prints. DEM and DFL: blue. REP: red." For every other committee, from its own filed spending in the cycle: "Share = blue / (blue + red).
  0.90 or more: blue. 0.10 or less: red. Between: grey (mixed)." State committees take the party the state prints, else the state's candidate
  list, else the party in the name; else grey ("no party side").
- Names: a fuller or former name follows a filed abbreviation only where the FEC committee master tables give one (names_glossed.tsv): HMP
  (House Majority PAC, the name in the 2020 and 2022 tables). SMP, FF PAC, AB PAC and DSCC appear under no other name in those tables and are
  printed as filed.

## Money on no public file, or not tied to him
- Gifts to 501(c)(4) groups are on no public file. Gifts under the itemisation floors of the filings are not itemised.
- not_tied.tsv lists lines in his name that the filings do not tie to him (another employer, no place): for example three lines of
  1,000,000.00 in total to Center Street PAC filed under "HOFFMAN, REID G" with another place and employer NONE.
- Names that fail the name test (a Nebraska line spelled HOFFMANN, 150,000.00; a San Francisco line spelled ReidGarrett) are not counted.
