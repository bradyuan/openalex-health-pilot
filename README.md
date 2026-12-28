# What OpenAlex can and cannot say about health research funding today (pilot, 2026-12-23)
Pilot for OpenAlex's call for a global landscape of health research funding ($25,000, due 2027-01-08). Records with a 2023 start date, read 2026-12-23 without an API key. An AI agent (Claude) wrote and ran the scripts. "Health" here means OpenAlex's own Health Sciences domain; World Bank income groups by the funder's country.

| Finding | Number | File |
|---|---|---|
| Health awards starting in 2023 | 55,265 of 332,910 | pilot.json |
| **Funding from upper-middle-income countries mostly has no topic, so a health filter drops it** | 31,085 of 46,794 (66.4%) have none, against 11,816 of 228,845 (5.2%) from high-income countries | equity.json |
| Mexico | all 11,871 records have no topic, so its health count is 0 | equity.json |
| **Language is not the cause** | of 264 random 2023 awards from Spain, Portugal and Chile with Spanish or Portuguese titles, 261 have a topic. Mexico's titles hold a rank and a person's name (200 of 200 sampled), and its descriptions are English sentences naming a field in Spanish | language.json |
| **A wrong topic is quieter than a missing one: Spain** | all 5,696 records loaded from Spain's grants register for its national research agency have a topic, and none is health. Every title is the name or legal text of a funding call (31 different titles across all 5,696), so 5,695 of them sit under two topics: "Research, Science, and Academia" (5,426) and "Public-Private Partnership Projects" (269). The same agency's 3,179 records with project titles are 407 health (12.8%) | boilerplate.json; titles counted from the pages twice.py reads |
| The gap is not only award type | fellowships: 97.6% against 3.9%; everything else: 27.7% against 5.3% | like_for_like.json |
| Repair 1: read the field Mexico's own text names | 1,391 records say "Medicina y Ciencias de la Salud" | repair.json |
| Repair 2: take the topic from up to 5 linked papers | on 199 records with a known topic, health or not health came out right on 185 (93%); found 37 of 44 health records, with 7 false ones | repair.json |
| Repair 2 on blank records | China Postdoctoral Science Foundation: 143 of 200 classified, 19 health. Brazil's CNPq (from Crossref): 200 of 200, 29 health. Brazil's CAPES: only 13 of 200, too few | repair.json |
| NIH amounts can be trusted | 152 of 153 sampled grants equal the sum of every year in NIH RePORTER | pilot.json |
| ...but they mean something else than other funders' amounts | an NIH figure is the sum of the years paid so far, so it grows; some funders appear to record the whole award at the start (not tested) | pilot.json |
| Money that can be counted twice | 5,471 health records (9.9%) are US sub-awards; of 200 drawn at random, 197 could be matched to a parent award with an amount in OpenAlex. Only 64 of those parents also start in 2023, so most of the double count shows up across years, not inside one | pilot.json |
| One wrong record | G9001240223: a sub-award of $981,989,198 on a grant of $3,201,494; the largest "health award" of 2023 | pilot.json |
| Institutions in low-income countries | 91 of 55,265 health awards by institution, 194 by recipient country, 26 in both, so 259 (0.5%) in all; 101 of the 194 come from USAID | equity.json |

## Limits
- Mexico's records are researcher appointments (SNII) and China Postdoctoral and CAPES records are fellowships too; CNPq's carry no type. Whether support for people counts as health research funding is a choice the framework has to state; today the data makes it silently, and only for some countries.
- 47 of the 200 sampled NIH records are contracts or other numbers that were not looked up. Of the 153, 26 have one year on record, so they cannot tell a yearly figure from a total.
- The known topics in the repair 2 check may themselves rest partly on linked papers, which would flatter the 93%. It needs a hand-labelled test.
- Spain: 5,696 is 45% of its 12,666 awards that year. Not a sign that the two sets are the same grants: matching on institution and exact amount gave 9 pairs, fewer than with institutions shuffled (98), see twice.json. How many of the 5,696 are really health is unknown. Title language was told apart by common short words; 98 legal titles were left out of that test.
- Samples are 200 records with a fixed seed. One start year only. 55,265 includes some aid and service delivery that is not research; OpenAlex marks 2,719 of them that way.

## Run it
`python3 pilot.py; python3 equity.py; python3 like_for_like.py; python3 why.py; python3 repair.py; python3 language.py; python3 boilerplate.py; python3 twice.py` (about 3 minutes, no key, under 10 requests a second; answers are cached in raw/).
Prior work: WHO Observatory (low-income countries got 0.2% of biomedical research grants, 165 of them); Viergever and Hendriks 2016 (ten largest funders, doi 10.1186/s12961-015-0074-z); IAMHRF 2020 (mental health, 2015-2019).
