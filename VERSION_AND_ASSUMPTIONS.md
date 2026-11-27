# Version and assumptions

Workbench v1.1, built 26 Nov 2026 (standard output applied).

| Part | Version |
|---|---|
| Engine | 06_ENGINE_v7 (frozen, file unchanged). Its old profession selection (sets A to E, C-1 and C-2 libraries, recurrence) is not used; scores and house strength are unchanged |
| Labels | Four frozen lists v1: Core Professions v1 (Lists 1 to 3) and the 4th list v3 (41 professions) |
| Chart calculation | Swiss Ephemeris via pyswisseph; sidereal, Lahiri ayanamsa; mean Rahu; Ketu 180 degrees opposite; whole-sign houses; Ascendant by Placidus cusp calculation, sign taken |
| Check done | Positions of 10 dataset charts reproduced within 1 arc-minute (Ascendant exact on 9 of 10; one differed by 5.6 arc-minutes) |

## Assumptions built in (the package owner's, open to change)
1. Supporters (List 2 and List 4's supporter column) appear on a separate "supported by" line and are never counted as direct.
2. A profession's rank is the share of its own direct items (house, planet or combo) present in the rule's triggers. Ties are shown in list order.
3. Combos in List 4 count only when both parts are present among the triggers (planet-planet, planet-house, house-house).
4. "Kendra" is counted from the lagna unless a rule says the Moon. Rahu and Ketu are included in "planet" unless a rule lists planets.
5. Dasha shows main periods only (the engine has no sub-periods).
6. EDU-17 (asked from the user) counts as No when not given; this affects only the education scores UES and HES.
7. Planetary war uses declinations from the ephemeris.
8. A birth-time check reports how many minutes the lagna is from changing sign (4 minutes per degree, approximate).
9. Template rules R1 to R8 are starters; their wording is the package owner's.

## Standard output rules (v1.1)
10. No parivartana in a chart: predict from each sambandha, one set per sambandha.
11. Axis indicators (UES, HES, IND, DEP, HCD, GOV, SP, ST, PVT, ODD, BUS) are always shown, original scoring.
12. All Sports professions are clubbed into one entry "Sports"; every other profession stays separate. The provisional marker is not shown. Section order: recurring and less frequent first, then the rule blocks; there is no separate clubbed-professions section.
13. Groups are not shown anywhere (ruling of 26 Nov). Each rule block shows the strongest direct professions and the supporting professions by name.
14. Strongest professions are ranked by rarity of the matched items (rarer items count more), then share of own items, then name.
15. Recurring and less frequent: a profession is "recurring" if two or more predictions point to it, "less frequent" if only one does, shown under that prediction's heading.
16. Kendra headings carry no planet names; parivartana and sambandha headings carry the pair.
17. Sambandha is ignored when a parivartana exists.

18. Combo rule: a profession that List 4 defines with a combo (Songwriter, Rapper, Inventor, Medical researcher) is invoked only by its combo, both parts present. Its single planet or single house items, direct or supporter, are ignored. This is applied by the program; the frozen list file is not edited.

19. Retired professions: Sports doctor, Personal trainer, Martial arts teacher or organiser, Obstetrician and Therapist or analyst are not defined by the core lists (Lists 1 and 3) and have no combo, so they never appear. The name index therefore holds 36 names before the Bucket B ruling (see 20); the four combo professions remain the only combos. The frozen list file is not edited.

## Not included
- Any chart data.
- Statistical tests, chance baselines, a ledger or held-out sets.
- Accuracy claims about any rule or label.
20. Bucket B subtypes dropped (ruling of 26 Nov): Combat sports, Mechanical engineer, Computer engineer, Astronaut, Test pilot, Physicist, Filmmaker, TV host and Alchemist are subtypes of things the core lists already name, so they never appear. The name index holds 27 names, including the four combo professions. Sports still appears through Sports person. The frozen list file is not edited.
21. Project version (flat): same program and labels as the folder version, with all files in one folder so they can be added to a Claude Project one by one. Paths in workbench.py point to the same folder.
22. List 4 rebuilt (ruling of 26 Nov): List 4 holds only combos. The 23 other profession names are matched from the wording of Lists 1 and 3 by the keyword table NAME_RULES in workbench.py; single planet or house signification is never read from List 4. Supporters are neighbouring wording plus List 2 karakas, under this rule (ruling of 26 Nov): a planet that is karaka of a house supports only the traits its List 2 signification names (for example Mars, karaka of house 3: courage, enterprise, prowess), never the house's other work (Mars does not support Author). This holds for all planets and houses. A conditional clause in List 1 (house 1: 'when influenced by Mars: ...') is not treated as a single signification. The frozen list file is not edited. Items 1, 2, 3 and 18 to 20 above are read with this rebuild: the old List 4 direct and supporter columns are no longer used for the 23 names.
23. Display name (ruling of 26 Nov): the profession shown as Clergy in the frozen List 4 is shown as "Spiritual person" in the name index and all output. The matching items are unchanged. The frozen list file is not edited.
24. Renames (ruling of 26 Nov): Lawyer is shown as "Legal Professions", University professor as "Higher Education and Academia", Actor as "Performing Arts", Aerospace or aeronautical engineer as "Aerospace and Aviation". Matching items are unchanged. The frozen list file is not edited.
25. Name index extended (ruling of 26 Nov, on the coverage check of Lists 1 and 3): 42 names were added (table NEW_NAMES in workbench.py), so the index holds 69 names. Single planets reach several names, one for each profession group under the planet in List 3. Direct items of existing names changed: Businessman gains H3 and H11; Chef gains Moon; Scientist gains H8 and Rahu; Pharmacologist gains Sun and Ketu; Physician gains H12; Spiritual person gains H12 (all were supporters or absent before, now direct). Executive loses H6 as a supporter (administrative employment now belongs to "Clerk or administrative employee"). New names have direct items taken from the wording of Lists 1 and 3 and only a few List 2 karaka supporters (Teacher: Mercury; Transport or automobile professional: Venus). The assignment of each trait to a name is an assumption made by Claude on the user's instruction to place traits in an existing name where one fits and otherwise to create one.
26. Traits left out of the index (no profession in them): personal branding or self-made public roles, public figures and prominent societal professionals, financial bonus-earning roles, secretive or illegal fields, high-risk exploratory work, butchers. "Rahu behaves like Saturn" and "Ketu behaves like Mars" are notes, not professions.
27. Combo display (ruling of 26 Nov): in the name index a combo is shown as a pair joined by + (for example Rahu + Mars), with no COMBO label. A pair joined by + needs both parts present; items separated by ; are single items.
28. Standard rules (ruling of 26 Nov): R5 Strongest house is now a standard rule beside R1 Kendra and R2 Parivartana. It uses the highest-scoring house tier only and brings in that house's names only. When house 4 or house 12 is the strongest and has no names it gives no label (house 4 and 12 now have names, so this gap is closed for most charts). Recurring lines now count names across the three rules.
