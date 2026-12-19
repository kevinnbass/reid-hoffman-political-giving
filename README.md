# Reid Hoffman's political giving on the public record: the floor

Three cards (four pictures) and the tables behind every mark on them.

- **card_1_total_by_kind.png**: more than $150 million on the public record; the floor ($150.9 million+, in 1,127 lines of public filings,
  election cycles 2007-2008 to 2025-2026), split by side (Democratic side blue, Republican side red, no party side grey), and one row per
  kind of recipient.
- **card_2_largest_recipients.png** and **card_2b_largest_recipients_ranks_11_to_20.png**: the largest recipients of the floor by name, ranks
  1 to 20 (21 recipients: two tie at rank 20, and a block never ends inside a tie),
  each bar in its side's colour, bars on one scale across both pictures. A fuller name in grey follows a filed abbreviation only where a
  public record on file gives one (names_glossed.tsv).
- **card_3_every_republican_side_recipient.png**: every Republican-side recipient of the floor, with the dates of the gifts and the dollars.

Each picture has an .html twin (positioned text, same words) in cards/. Each card says "at least" once; every figure on it is a floor.

## The floor
The floor is the set of gift lines that two independent counts of the public filings (FEC, IRS Form 8872, state agencies) BOTH count, as the
same line, with the same amount to the cent and the same kind of recipient, less any line the count's owner holds out as doubtful (one line of 500.00). Every
dollar on the cards is carried by both counts, so every number is a floor; amounts are printed rounded down.

Floor: 150,936,624.29 dollars in 1,127 lines (1,091 lines above zero, 8 of them his own independent spending, and 36 refund lines netted).
The arithmetic that ties it to both counts, by layer, side, kind and cycle, is in floor_tables/FLOOR_SUMMARY.md.

## Files
- cards/: the four pictures, their .html twins, elements.tsv (every printed text and number with its table, row selector and column).
- floor_tables/: lines.tsv (the floor lines: the common columns, then each count's key, colour and the rule that set the colour),
  recipients.tsv, by_category_colour.tsv, colour_ladder.tsv, largest_lines.tsv, not_tied.tsv (lines both counts list as not tied to him),
  outside_the_floor.tsv, names_glossed.tsv, FLOOR_SUMMARY.md, FROZEN.sha256.
- outside_the_floor.tsv and names_glossed.tsv (also at the top).
- build/: the card builder (card.py, rebuild.py, the word, kind and step tables, the fonts with their licences).
- floor_build/: floor.py (the join of the two counts), summary.py (FLOOR_SUMMARY.md), glosses.py (names_glossed.tsv from the FEC committee
  master tables), facts.py (a fact sheet for writers).
- LIMITS.md, REPRODUCE.md, MANIFEST.sha256.

The filings' own fields (names, employers, cities) are as filed; the cards print recipient names title-cased where the filing is in capitals.

## Every printed number and its table cell
Read "by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum)" as: that table, the rows where those columns hold those
values, that column, summed. Amounts are printed rounded down.

| card | printed | element | table, rows, column |
|---|---|---|---|
| card_1_total_by_kind | $150 million | 1.title1 | by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | $137.5 million | 1.title2.blue | by_category_colour.tsv | category=ALL;colour=blue;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | 91.1% | 1.title2.blue | by_category_colour.tsv | category=ALL;colour=blue;cycle=ALL | dollars (sum) / by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | $970,304 | 1.title2.red | by_category_colour.tsv | category=ALL;colour=red;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | 0.6% | 1.title2.red | by_category_colour.tsv | category=ALL;colour=red;cycle=ALL | dollars (sum) / by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | $12.4 million | 1.title2.grey | by_category_colour.tsv | category=ALL;colour=grey;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | 8.2% | 1.title2.grey | by_category_colour.tsv | category=ALL;colour=grey;cycle=ALL | dollars (sum) / by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | $150.9 million+ | 1.big.num | by_category_colour.tsv | category=ALL;colour=ALL;cycle=ALL | dollars (sum) |
| card_1_total_by_kind | 1,127 | 1.big.label | lines.tsv |  | line_key (count) |
| card_1_total_by_kind | 2007-2008 | 1.big.label | by_category_colour.tsv | category=ALL;colour=ALL;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | cycle (min) |
| card_1_total_by_kind | 2025-2026 | 1.big.label | by_category_colour.tsv | category=ALL;colour=ALL;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | cycle (max) |
| card_1_total_by_kind | $59,806,385 | 1.row.super_pacs.usd | by_category_colour.tsv | category=super_pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 73 | 1.row.super_pacs.lines | by_category_colour.tsv | category=super_pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $650,000 | 1.row.super_pacs.part.red | by_category_colour.tsv | category=super_pacs;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $5,025,000 | 1.row.super_pacs.part.grey | by_category_colour.tsv | category=super_pacs;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $36,826,623 | 1.row.hybrid_pacs.usd | by_category_colour.tsv | category=hybrid_pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 77 | 1.row.hybrid_pacs.lines | by_category_colour.tsv | category=hybrid_pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $250,000 | 1.row.hybrid_pacs.part.red | by_category_colour.tsv | category=hybrid_pacs;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $40,000 | 1.row.hybrid_pacs.part.grey | by_category_colour.tsv | category=hybrid_pacs;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $32,064,034 | 1.row.states.usd | by_category_colour.tsv | category=state_AZ|state_CA|state_CO|state_FL|state_GA|state_HI|state_IA|state_IL|state_IN|state_LA|state_MA|state_MD|state_MI|state_NC|state_NJ|state_NY|state_OH|state_OR|state_PA|state_RI|state_VA|state_VT|state_WI;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 233 | 1.row.states.lines | by_category_colour.tsv | category=state_AZ|state_CA|state_CO|state_FL|state_GA|state_HI|state_IA|state_IL|state_IN|state_LA|state_MA|state_MD|state_MI|state_NC|state_NJ|state_NY|state_OH|state_OR|state_PA|state_RI|state_VA|state_VT|state_WI;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $23,504 | 1.row.states.part.red | by_category_colour.tsv | category=state_AZ|state_CA|state_CO|state_FL|state_GA|state_HI|state_IA|state_IL|state_IN|state_LA|state_MA|state_MD|state_MI|state_NC|state_NJ|state_NY|state_OH|state_OR|state_PA|state_RI|state_VA|state_VT|state_WI;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $3,274,525 | 1.row.states.part.grey | by_category_colour.tsv | category=state_AZ|state_CA|state_CO|state_FL|state_GA|state_HI|state_IA|state_IL|state_IN|state_LA|state_MA|state_MD|state_MI|state_NC|state_NJ|state_NY|state_OH|state_OR|state_PA|state_RI|state_VA|state_VT|state_WI;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $6,904,171 | 1.row.joint.usd | by_category_colour.tsv | category=joint;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 75 | 1.row.joint.lines | by_category_colour.tsv | category=joint;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $20,000 | 1.row.joint.part.red | by_category_colour.tsv | category=joint;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $5,110,399 | 1.row.irs_527.usd | by_category_colour.tsv | category=irs_527;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 31 | 1.row.irs_527.lines | by_category_colour.tsv | category=irs_527;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $3,550,400 | 1.row.irs_527.part.grey | by_category_colour.tsv | category=irs_527;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $4,514,212 | 1.row.own_spending.usd | by_category_colour.tsv | category=own_spending;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 8 | 1.row.own_spending.lines | by_category_colour.tsv | category=own_spending;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $3,341,799 | 1.row.party.usd | by_category_colour.tsv | category=party;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 86 | 1.row.party.lines | by_category_colour.tsv | category=party;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $10,000 | 1.row.party.part.red | by_category_colour.tsv | category=party;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $25,000 | 1.row.party.part.grey | by_category_colour.tsv | category=party;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $1,365,648 | 1.row.candidates.usd | by_category_colour.tsv | category=candidates;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 423 | 1.row.candidates.lines | by_category_colour.tsv | category=candidates;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $13,900 | 1.row.candidates.part.red | by_category_colour.tsv | category=candidates;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $17,900 | 1.row.candidates.part.grey | by_category_colour.tsv | category=candidates;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $699,950 | 1.row.other_federal.usd | by_category_colour.tsv | category=conduit_self|not_in_master|not_mapped;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 70 | 1.row.other_federal.lines | by_category_colour.tsv | category=conduit_self|not_in_master|not_mapped;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $500,000 | 1.row.other_federal.part.grey | by_category_colour.tsv | category=conduit_self|not_in_master|not_mapped;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $303,400 | 1.row.pacs.usd | by_category_colour.tsv | category=pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | 15 | 1.row.pacs.lines | by_category_colour.tsv | category=pacs;colour=blue|red|grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | lines (sum) |
| card_1_total_by_kind | $2,900 | 1.row.pacs.part.red | by_category_colour.tsv | category=pacs;colour=red;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_1_total_by_kind | $7,700 | 1.row.pacs.part.grey | by_category_colour.tsv | category=pacs;colour=grey;cycle=2008|2010|2012|2014|2016|2018|2020|2022|2024|2026 | dollars (sum) |
| card_2_largest_recipients | 1 | 2.1.page | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | 2 | 2.1.page | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | 21 | 2.1.title1 | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $121.2 million | 2.1.title1 | recipients.tsv | destination_id=WI:300054|C00918268|C00495028|C00669259|C00804856|C00484642|C00915595|C90019498|C00752691|C00658476|PA:20160016|C00492140|C00857177|C00804823|C00786830|C00744946|EIN823276502|C00042366|EIN521304889|C00850040|C00701888 | dollars (sum) |
| card_2_largest_recipients | 1 | 2.1.sub | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | 10 | 2.1.sub | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | 1. | B.top.01.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $23,910,000 | B.top.01.usd | recipients.tsv | destination_id=WI:300054 | dollars (sum) |
| card_2_largest_recipients | 2. | B.top.02.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $16,500,000 | B.top.02.usd | recipients.tsv | destination_id=C00918268 | dollars (sum) |
| card_2_largest_recipients | 3. | B.top.03.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $15,803,000 | B.top.03.usd | recipients.tsv | destination_id=C00495028 | dollars (sum) |
| card_2_largest_recipients | House Majority PAC | B.top.03.gloss | names_glossed.tsv | destination_id=C00495028;status=glossed | gloss_printed (first) |
| card_2_largest_recipients | 4. | B.top.04.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $10,250,000 | B.top.04.usd | recipients.tsv | destination_id=C00669259 | dollars (sum) |
| card_2_largest_recipients | 5. | B.top.05.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $9,490,000 | B.top.05.usd | recipients.tsv | destination_id=C00804856 | dollars (sum) |
| card_2_largest_recipients | 6. | B.top.06.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $8,550,000 | B.top.06.usd | recipients.tsv | destination_id=C00484642 | dollars (sum) |
| card_2_largest_recipients | 7. | B.top.07.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $5,500,000 | B.top.07.usd | recipients.tsv | destination_id=C00915595 | dollars (sum) |
| card_2_largest_recipients | 8. | B.top.08.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $4,514,212 | B.top.08.usd | recipients.tsv | destination_id=C90019498 | dollars (sum) |
| card_2_largest_recipients | 9. | B.top.09.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $4,228,000 | B.top.09.usd | recipients.tsv | destination_id=C00752691 | dollars (sum) |
| card_2_largest_recipients | 10. | B.top.10.rank | (a rank or count of the rows drawn on the card) |
| card_2_largest_recipients | $3,141,207 | B.top.10.usd | recipients.tsv | destination_id=C00658476 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 2 | 2.2.page | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 2 | 2.2.page | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 21 | 2.2.title1 | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $121.2 million | 2.2.title1 | recipients.tsv | destination_id=WI:300054|C00918268|C00495028|C00669259|C00804856|C00484642|C00915595|C90019498|C00752691|C00658476|PA:20160016|C00492140|C00857177|C00804823|C00786830|C00744946|EIN823276502|C00042366|EIN521304889|C00850040|C00701888 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 11 | 2.2.sub | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 20 | 2.2.sub | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 2 | 2.2.sub.tie | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 20 | 2.2.sub.tie | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | 11. | B.top.11.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $2,150,000 | B.top.11.usd | recipients.tsv | destination_id=PA:20160016 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 12. | B.top.12.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $2,000,000 | B.top.12.usd | recipients.tsv | destination_id=C00492140 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 12. | B.top.13.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $2,000,000 | B.top.13.usd | recipients.tsv | destination_id=C00857177 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 14. | B.top.14.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,880,000 | B.top.14.usd | recipients.tsv | destination_id=C00804823 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 15. | B.top.15.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,781,000 | B.top.15.usd | recipients.tsv | destination_id=C00786830 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 16. | B.top.16.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,685,400 | B.top.16.usd | recipients.tsv | destination_id=C00744946 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 17. | B.top.17.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,675,000 | B.top.17.usd | recipients.tsv | destination_id=EIN823276502 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 18. | B.top.18.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,647,700 | B.top.18.usd | recipients.tsv | destination_id=C00042366 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 19. | B.top.19.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,543,333 | B.top.19.usd | recipients.tsv | destination_id=EIN521304889 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 20. | B.top.20.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,500,000 | B.top.20.usd | recipients.tsv | destination_id=C00850040 | dollars (sum) |
| card_2b_largest_recipients_ranks_11_to_20 | 20. | B.top.21.rank | (a rank or count of the rows drawn on the card) |
| card_2b_largest_recipients_ranks_11_to_20 | $1,500,000 | B.top.21.usd | recipients.tsv | destination_id=C00701888 | dollars (sum) |
| card_3_every_republican_side_recipient | 14 | 3.title1 | recipients.tsv | colour=red | destination_id (count_distinct) |
| card_3_every_republican_side_recipient | $970,304 | 3.title1 | recipients.tsv | colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | $500,000 | B.red.01.usd | recipients.tsv | destination_id=C00523589;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2022-01-25 | B.red.01.date_lo | lines.tsv | destination_id=C00523589;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2022-01-25 | B.red.01.date_hi | lines.tsv | destination_id=C00523589;colour=red | date (max) |
| card_3_every_republican_side_recipient | $250,000 | B.red.02.usd | recipients.tsv | destination_id=C00828061;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2023-11-15 | B.red.02.date_lo | lines.tsv | destination_id=C00828061;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2023-11-15 | B.red.02.date_hi | lines.tsv | destination_id=C00828061;colour=red | date (max) |
| card_3_every_republican_side_recipient | $150,000 | B.red.03.usd | recipients.tsv | destination_id=C00868935;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2024-03-04 | B.red.03.date_lo | lines.tsv | destination_id=C00868935;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2024-03-04 | B.red.03.date_hi | lines.tsv | destination_id=C00868935;colour=red | date (max) |
| card_3_every_republican_side_recipient | $20,000 | B.red.04.usd | recipients.tsv | destination_id=C00549782;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2018-09-19 | B.red.04.date_lo | lines.tsv | destination_id=C00549782;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2018-09-19 | B.red.04.date_hi | lines.tsv | destination_id=C00549782;colour=red | date (max) |
| card_3_every_republican_side_recipient | $13,704 | B.red.05.usd | recipients.tsv | destination_id=OH:12883;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2022-02-24 | B.red.05.date_lo | lines.tsv | destination_id=OH:12883;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2022-02-24 | B.red.05.date_hi | lines.tsv | destination_id=OH:12883;colour=red | date (max) |
| card_3_every_republican_side_recipient | $10,000 | B.red.06.usd | recipients.tsv | destination_id=C00042622;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.06.date_lo | lines.tsv | destination_id=C00042622;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.06.date_hi | lines.tsv | destination_id=C00042622;colour=red | date (max) |
| card_3_every_republican_side_recipient | $5,800 | B.red.07.usd | recipients.tsv | destination_id=C00384529;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2022-06-01 | B.red.07.date_lo | lines.tsv | destination_id=C00384529;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2022-06-01 | B.red.07.date_hi | lines.tsv | destination_id=C00384529;colour=red | date (max) |
| card_3_every_republican_side_recipient | $5,000 | B.red.08.usd | recipients.tsv | destination_id=MA:11035;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.08.date_lo | lines.tsv | destination_id=MA:11035;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.08.date_hi | lines.tsv | destination_id=MA:11035;colour=red | date (max) |
| card_3_every_republican_side_recipient | $3,800 | B.red.09.usd | recipients.tsv | destination_id=NJ:327298;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2013-02-13 | B.red.09.date_lo | lines.tsv | destination_id=NJ:327298;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2013-02-13 | B.red.09.date_hi | lines.tsv | destination_id=NJ:327298;colour=red | date (max) |
| card_3_every_republican_side_recipient | $2,900 | B.red.10.usd | recipients.tsv | destination_id=C00607556;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2022-02-24 | B.red.10.date_lo | lines.tsv | destination_id=C00607556;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2022-02-24 | B.red.10.date_hi | lines.tsv | destination_id=C00607556;colour=red | date (max) |
| card_3_every_republican_side_recipient | $2,700 | B.red.11.usd | recipients.tsv | destination_id=C00473827;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-10-25 | B.red.11.date_lo | lines.tsv | destination_id=C00473827;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-10-25 | B.red.11.date_hi | lines.tsv | destination_id=C00473827;colour=red | date (max) |
| card_3_every_republican_side_recipient | $2,700 | B.red.12.usd | recipients.tsv | destination_id=C00540302;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-11-08 | B.red.12.date_lo | lines.tsv | destination_id=C00540302;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-11-08 | B.red.12.date_hi | lines.tsv | destination_id=C00540302;colour=red | date (max) |
| card_3_every_republican_side_recipient | $2,700 | B.red.13.usd | recipients.tsv | destination_id=C00443218;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-06-30 | B.red.13.date_lo | lines.tsv | destination_id=C00443218;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-06-30 | B.red.13.date_hi | lines.tsv | destination_id=C00443218;colour=red | date (max) |
| card_3_every_republican_side_recipient | $1,000 | B.red.14.usd | recipients.tsv | destination_id=MA:14955;colour=red | dollars (sum) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.14.date_lo | lines.tsv | destination_id=MA:14955;colour=red | date (min) |
| card_3_every_republican_side_recipient | 2017-07-31 | B.red.14.date_hi | lines.tsv | destination_id=MA:14955;colour=red | date (max) |
