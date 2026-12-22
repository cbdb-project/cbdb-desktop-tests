# CBDB-Desktop — Issues Report

_A respectful summary of issues uncovered during automated regression testing._

_Build under test: CBDB-Desktop_Build_20261221.7z_

_Generated 2026-12-22 09:08 UTC from a run of 1688 tests (642s)._

Dear maintainer,

Below is a summary of the issues we uncovered while building an automated regression-test suite for CBDB-Desktop. We hope this report is useful as you continue your wonderful stewardship of this dataset, and we sincerely thank you for the immense work that has gone into building it.

Most of the issues below were found by launching the shipped `cbdb.exe` and driving its own HTTP endpoints against the shipped database; the rest were found by reading the shipped page templates, Go sources and release archive, which is the honest way to describe a defect that needs no query to demonstrate. Either way, nothing here re-implements the application's logic, so what is described is what the released program does. The band on each issue is a kind as much as a rank: P0 to P2 run from worse to less bad, but P3 onwards name categories -- packaging, data integrity, a feature no page can reach -- so a P5 is not milder than a P3, and the text printed beside each band says what it means. Each entry includes a short description, the measurement that establishes it, step-by-step reproduction, and a suggested fix.

We have not tried to set your priorities: the bands describe what we measured, not what your users are asking for, and you are far better placed than we are to judge which of these matter. Several are silent -- the application gives a wrong or partial answer with no error shown -- and we have said so plainly where that is the case, because it is the kind of thing that is easy to miss and hard to notice later. Nothing here needs to be answered today.

## How this run went

| outcome | count |
| --- | --- |
| passed | 1468 |
| failed | 9 |
| xfailed (agreed to leave for now) | 31 |
| skipped | 180 |

Every one of the 9 failures is a test that demonstrates an issue below.

## What the suite covers

| Area | Tests | What it checks |
| --- | --- | --- |
| The distribution itself | 65 | That the tree under test really is the shipped archive, file by file |
| The application process | 13 | That the shipped binary starts, serves, and releases its database |
| Every registered route | 17 | Every route read out of the shipped Go source, driven for real |
| Passing a result from one form to another | 21 | The stored-person list: what one form stores, another recalls |
| The Code Tables Look-up form | 11 | Every code table it lists: counted as the database holds it, delivered page by page, sorted, searched, and written whole to the codebook workbook |
| The Association Pairs form's intermediaries | 4 | That every person a 2-node query reports lies on a path between the two seeds, read off the reply's own network, in all four shapes of the query |
| Each page against its own handler | 19 | Whether the two halves of a form agree about the request and the reply -- a control the handler never reads, a reply the page cannot read, a capability with no way in |
| Whether each page's JavaScript still parses | 38 | A form keeps all its behaviour in one inline script, so a syntax error in it leaves every control on the page dead while the page still loads -- read out of the shipped templates, with no browser |
| The code and address lists | 38 | The dropdowns each form offers before a query is run |
| The Group Data form | 7 | Its five section switches driven one at a time, and what it answers when every one of them is off |
| The Entry and Status pickers | 4 | Their type trees: that every type offered has codes somewhere beneath it, and that every parent named is a type that exists |
| The Networks form's filters | 15 | Its kin and non-kin switches, the sex filter, and each of the association categories that select anything, driven on its own |
| The Query Builder's grid, cell by cell | 34 | Its eleven operators, four aggregates, sort row, join kinds and what it does with a cell it cannot parse |
| The Query Builder | 21 | Its whitelist, the SQL it shows the user, and its guards |
| The six single-query forms | 57 | Entry, office, status, texts, associations, places — queries and exports |
| The forms that remember | 24 | Kinship, networks, association pairs, group data — working lists |
| Index-address rankings | 12 | The only endpoints that rewrite CBDB data rather than scratch |
| Every filter, on inputs read from the data | 420 | One query per populated combination the shipped database has, plus every switch turned both ways |
| Every export button | 503 | Every file-producing endpoint pressed, and the files they return read back |
| The pages in a real browser | 26 | That every page loads without throwing, and that a control waiting on the user un-greys when they do it |
| English, Traditional and Simplified labels | 153 | Every translated label, from the templates and from the screen: all three languages present, each Chinese text in its own script, and agreement with the CBDB label glossary and across forms |
| The language a form opens in | 47 | That every form opens in the language the reader's browser asks for, applies the mapping the developers specified, and remembers a choice made on one form when the next one is opened |
| Each form's Help button | 3 | That every help file a page names is served, and that Help opens the file for the language on screen |
| The shipped source | 22 | That the Go source shipped in Code/ is the source of the shipped cbdb.exe |
| The developers' release notes | 8 | That the notes shipped beside the tree convert to Markdown faithfully, and identically every time |
| Two tabs at once | 3 | Whether one query can replace what another was about to export |
| The working tables | 7 | Which form owns which scratch table, read out of the shipped Go |
| This run's own coverage | 5 | That every endpoint the shipped pages can reach was actually requested by this run |
| What was agreed to leave alone | 28 | That every waived outcome still names a check this run has, and that nothing else in the suite tolerates a failure |
| This report's own sources | 28 | That every issue below still cites real code, in both languages |
| This report itself | 35 | That it is reproducible from the run above, invents no issue, and drops none that was not agreed to be left alone |
| every test in this run | 1688 |  |

### What this round did not reach

The table above counts what was checked; it is not a list of what the application does.  A feature can appear in it because one narrow thing about it is checked -- that a button un-greys when it should, say -- while what the button produces is never read.  Where that is true of something this build added, the issue below says so in its own words.  Read a row as *this much was checked*, and an absent row as nothing at all.

## Summary

| ID | Priority | Status in this run | Issue |
| --- | --- | --- | --- |
| CBDB-D-011 | P3 | CONFIRMED | The shipped database holds a developer's Networks session: Su Shi's network at node distance 2, 17,898 edges and 4,158 people, in five scratch tables |
| CBDB-D-012 | P3 | CONFIRMED | Five dated working copies ship beside the live files: four page templates of 2026-11-11 and a Kinship source of 2026-11-23 |
| CBDB-D-013 | P6 | CONFIRMED | On seven forms the 简 switch cannot reach the markers the page writes beside a selection -- [多選], [全部所濾], (搜尋), [輸入的人名] -- so they stay in Traditional |

## Table of contents

- [CBDB-D-011 — The shipped database holds a developer's Networks session: Su Shi's network at node distance 2, 17,898 edges and 4,158 people, in five scratch tables](#cbdb-d-011--the-shipped-database-holds-a-developers-networks-session-su-shis-network-at-node-distance-2-17898-edges-and-4158-people-in-five-scratch-tables)
- [CBDB-D-012 — Five dated working copies ship beside the live files: four page templates of 2026-11-11 and a Kinship source of 2026-11-23](#cbdb-d-012--five-dated-working-copies-ship-beside-the-live-files-four-page-templates-of-2026-11-11-and-a-kinship-source-of-2026-11-23)
- [CBDB-D-013 — On seven forms the 简 switch cannot reach the markers the page writes beside a selection -- [多選], [全部所濾], (搜尋), [輸入的人名] -- so they stay in Traditional](#cbdb-d-013--on-seven-forms-the-简-switch-cannot-reach-the-markers-the-page-writes-beside-a-selection----多選-全部所濾-搜尋-輸入的人名----so-they-stay-in-traditional)
- [Severity legend](#severity-legend)
- [Reproducing this report](#reproducing-this-report)

## CBDB-D-011 — The shipped database holds a developer's Networks session: Su Shi's network at node distance 2, 17,898 edges and 4,158 people, in five scratch tables

**Affected area:** Data/CBDB.db: ZZ_SN_NETWORK, ZZ_SP_NETWORK, ZZ_SOCIAL_NETWORK_AGGREGATE, ZZ_NETWORK_LIST, ZZ_SIP_NETWORK

**Severity:** P3 — Packaging — the released files contain something they should not, or lack something they should.

**Where it comes from:** `release` — In how this particular release was assembled -- a working copy shipped in place of a freshly built one, a file that was not regenerated.  Fixed in the release process by whoever builds the distribution.

**Status in this run:** CONFIRMED

#### Description

A fresh install should start with every scratch table empty, and Build_20261124's did.  Build_20261221's database has five of the Networks form's tables filled: 17,898 edges (ZZ_SN_NETWORK), 4,158 people at node distance up to 2 (ZZ_SP_NETWORK), 12,465 aggregate rows, 16,123 working-list rows, and one selected person, 3767 Su Shi 蘇軾.  That is the query the developers' own note for this build asks testers to run ("Su Shi at distance 2"), so the database was packaged from the copy it was tried on rather than from a clean build.

#### Evidence

`test_a_fresh_install_starts_with_no_working_state` reads the staged master and finds {'ZZ_NETWORK_LIST': 16123, 'ZZ_SIP_NETWORK': 1, 'ZZ_SN_NETWORK': 17898, 'ZZ_SOCIAL_NETWORK_AGGREGATE': 12465, 'ZZ_SP_NETWORK': 4158}; all five are 0 in Build_20261124's database.  Driven on a copy (my probe): with no person chosen and no query run, GET /api/networks/page serves the 17,898 edges, and POST /api/networks/export-results returns a ZIP whose Networks_UTF8.tsv (6.1 MB) and NetworkPeople_UTF8.tsv begin with Su Shi.  The page's own export buttons stay disabled until the user's query, which replaces the tables, so no reader of the page reaches it.

#### Impact

Nothing a historian sees through the pages.  It is someone else's result inside every copy of the release, served to anything that calls the API before a query, and a sign the database was not produced by the build pipeline -- which is what every other assurance about it rests on.

#### Steps to reproduce

1. Open Data/CBDB.db from the archive in any SQLite tool.
2. SELECT COUNT(*) FROM ZZ_SN_NETWORK -- 17,898; SELECT * FROM ZZ_SIP_NETWORK -- Su Shi.

#### Suggested fix

Package the database from a clean build, or empty the ZZ_* scratch tables (and VACUUM) as the last packaging step.

#### Where it lives in the build

- `Data/CBDB.db`
- `Code/networks_form_backend.go:handlePage (serves the tables as they are)`
- `Code/networks_form_backend.go:handleExportResults (exports them as they are)`

#### Demonstrated by

- 1 × failed: `test_a_fresh_install_starts_with_no_working_state`

## CBDB-D-012 — Five dated working copies ship beside the live files: four page templates of 2026-11-11 and a Kinship source of 2026-11-23

**Affected area:** the archive: Templates/{office,places,status,texts}/, Code/

**Severity:** P3 — Packaging — the released files contain something they should not, or lack something they should.

**Where it comes from:** `release` — In how this particular release was assembled -- a working copy shipped in place of a freshly built one, a file that was not regenerated.  Fixed in the release process by whoever builds the distribution.

**Status in this run:** CONFIRMED

#### Description

Templates/office/office.index.20261111.html, places.index.20261111.html, status.index.20261111.html and texts.index.20261111.html sit beside each form's live index.html, and Code/kinship_form_backend.20261123.go.txt beside kinship_form_backend.go.  None of them is new in this build's notes; none was in Build_20261124's archive.  The server serves only index.html, so no page uses them.

#### Evidence

`test_the_distribution_ships_no_dated_working_copies` reads the archive's own member list (132 members) and names these five.  The four templates are older versions of the live pages: the live Texts page has the Source / 出處 columns the 2026-11-11 copy lacks.

#### Impact

None on what the program does.  A reader of the templates or the source -- a contributor, or this suite before its page list was read from the routes -- has two versions of five files and nothing saying which is live.

#### Steps to reproduce

1. List the archive: Templates/texts/ holds index.html and texts.index.20261111.html.

#### Suggested fix

Leave dated copies out of the archive.

#### Where it lives in the build

- `Templates/texts/texts.index.20261111.html`
- `Code/kinship_form_backend.20261123.go.txt`

#### Demonstrated by

- 1 × failed: `test_the_distribution_ships_no_dated_working_copies`

## CBDB-D-013 — On seven forms the 简 switch cannot reach the markers the page writes beside a selection -- [多選], [全部所濾], (搜尋), [輸入的人名] -- so they stay in Traditional

**Affected area:** Associations, Entry, Networks, Office, Places, Status, Texts: the Chinese selection boxes (place, office type, person)

**Severity:** P6 — Wording — a label on a page says the wrong thing, or says it in the wrong script, in one of the three display languages (English, Traditional or Simplified Chinese).  Judged against the CBDB label glossary by fixed rules; nothing the application computes is affected, but a reader can be misled about what a control does.

**Where it comes from:** `software` — In the application: cbdb.exe, its Go sources, its page templates, or the database builder's logic.  Fixed by the CBDB-Desktop developers.

**Status in this run:** CONFIRMED

#### Description

When a user selects several places, or all of a filtered list, the page writes the selection into a pair of boxes, English and Chinese, and marks it: `[Multi-select]` / `[多選]`, `[All Filtered]` / `[全部所濾]`.  Office does the same for a search (`(Search)` / `(搜尋)`), and Networks names an imported list `[Imported List]` / `[輸入的人名]`.  The Chinese markers are string literals in each page's script, not entries in its translation table, so choosing 简 leaves them in Traditional -- 25 literals across seven pages, copied form to form.  Each follows the search text the user typed in the picker, or stands alone when nothing was typed, so a Simplified page shows "[多選]" or "杭州 [多選]".

#### Evidence

`test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach` reads every translated page's script, skips comments and the translation tables, and lists each string literal holding a character all three OpenCC conversions to Simplified change: [多選] 14 times, [全部所濾] 8, and (全部搜尋), (搜尋), [輸入的人名] once each.  Read from the source, because the browser check reads a page before any selection is made.  The grids' Chinese column names, found by the same reader, were accepted as a convention on 2026-12-22 and are not part of this.  Reproduced in Chromium (my probe): Places with 简 chosen -- its Run Query button reads ▶ 查询 -- and two places handed to handleAddressSelection, as the address picker does, leaves the Chinese box reading "[多選]", or "杭州 [多選]" with a filter typed.

#### Impact

Cosmetic: a reader who chose 简 sees 多選, 全部所濾 or 搜尋 in Traditional in a Simplified page's selection box.

#### Steps to reproduce

1. Open Places, choose 简, and pick two places in the address picker.
2. The Chinese place box ends in [多選], in Traditional.

#### Suggested fix

Move the five markers into each page's translation table (one key each), or into the shared cbdb_language.js, and read them from there.

#### Where it lives in the build

- `Templates/places/index.html:586`
- `Templates/office/index.html:464 (officeTypeText)`
- `Templates/networks/index.html:971`

#### Demonstrated by

- 7 × failed: `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[associations]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[entry]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[networks]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[office]` (+3)
- 7 × passed: `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[association_pairs]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[browser]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[code_lookup]`, `test_no_page_writes_a_traditional_only_phrase_the_switch_cannot_reach[group_data]` (+3)

## Severity legend

- **P0** — Silent wrong answer — the application returns wrong or empty results, or produces a file nothing can read, with no error shown to the user.
- **P1** — Destructive write — a request rewrites stored data that it should not, and the previous state cannot be recovered.
- **P2** — Visible failure — the user's action fails with an error they see.  Usually a server error; sometimes a page that reports failure on a request that in fact succeeded.  The band is about what the user is shown, not about which half of the application went wrong.
- **P3** — Packaging — the released files contain something they should not, or lack something they should.
- **P4** — Data integrity — a reference in the shipped data does not resolve.
- **P5** — Unreachable feature — the application implements something no page can ask for.  The band says only that no user can get to it.  Whether the code behind it is correct is a separate question with a separate answer, so an unreachable feature that is also broken is recorded in both places rather than argued about in one.
- **P6** — Wording — a label on a page says the wrong thing, or says it in the wrong script, in one of the three display languages (English, Traditional or Simplified Chinese).  Judged against the CBDB label glossary by fixed rules; nothing the application computes is affected, but a reader can be misled about what a control does.

## Reproducing this report

The whole report is generated from one command. With the distribution zip named in `.env` as `CBDB_DESKTOP_ZIP`:

```powershell
.\run_tests.ps1
```

That stages the archive, launches the shipped binary against a private copy of the shipped database, runs 1688 tests, and rewrites these files. The suite never writes to the reference copy of `Data/CBDB.db` — every test runs against a per-session copy, so a run leaves the distribution exactly as it found it.

The test that demonstrates each issue is named under it. To run just one:

```powershell
python -m pytest tests -k test_searching_people_by_name_finds_them -v
```

