# AGENTS.md — context for future agent sessions on this project

Read this before touching anything. It is the accumulated cost of the
mistakes already made here, written down so nobody pays for them twice.

Sibling project: `../cbdb-user-mdb-tests` tests the Access `.mdb` front
end. Same purpose, completely different system under test, **no shared
code**. Do not import from it, and do not assume anything you know from
it applies here.

**Do not go and read it, either.** Everything from that project that
applies to this one has been absorbed into this file and into
`docs/skills/`: the data-driven input rule (§ *Inputs come from the
data*), the per-control coverage rule (§ *Coverage is the program's job*),
the build-independence rule (§ *Every run is a fresh assessment*), and
the prohibition on re-implementing the system under test (§ *ABSOLUTE
PROHIBITION*). If you find yourself wanting an answer from over there,
the answer belongs here and is missing — add it here.

---

## What this project is

CBDB-Desktop is the Go + SQLite rewrite of the China Biographical
Database front end, shipped to historians as
`cbdb-desktop_<YYYYMMDD>.zip`:

```
Bin/cbdb.exe          a Go HTTP server (gorilla/mux), ~31 MB -- at the
                      tree root, with Bin/ empty, in the 7z builds;
                      staging.AppLayout looks it up in either place
Data/CBDB.db          1.2 GB SQLite, 661,124 people; 135 tables
                      (incl. five ZZZ_NAMES_FTS_* shadow tables)
                      and 19 views
Data/qbe_schema.json  the Query Builder's table/column whitelist
Templates/<form>/     one index.html per form, plus pickers/ and qbe/
Static/               one stylesheet
Code/*.go             the source of the binary above -- *claimed*: see
                      test_build_provenance.py, and do not assume it
CBDBSetUpCode/*.go    the source of the separate database builder
*.docx, *.txt         the developers' revision notes, beside the tree
                      (since 20260925) -- converted to Markdown under
                      docs/release-notes/<archive stem>/ by
                      release_notes.py on every run
```

This repo runs that binary and asks it questions over HTTP. It exists to
catch what a data refresh or a rebuild breaks, and to hand the CBDB team
a report they can act on.

**Current state: 1688 tests collected against
`CBDB-Desktop_Build_20261221.7z`** (assessed 2026-12-22; last canonical
run, 2026-12-23: 1468 passed, 0 failed, 180 skipped, 40 waived -- the
three filed findings among them, waived that day after the developers
answered; endpoint coverage 108 of 108, nothing excused).  That build's 7z carries a
rebuilt `cbdb.exe` with the Kinship zero-limit fix -- and `dist/` beside
it was *not* refreshed (still 2026-11-24), so "check the dist binary"
means first checking which of the two is newer.  It added a form no
note mentions, **Code Tables Look-up** (`/LookAtCodeTables`,
`code_lookup_backend.go`; `test_code_lookup.py`), whose codebook is a
GET that streams an `.xlsx` -- the first export the name-based export
gate could not see, hence `exports.STANDALONE_EXPORTS` and the
Content-Disposition scan.  And it pages the Networks result 500 rows a
tab (`/api/networks/page`, Load All): **a Networks query now returns a
sample** on any large network, so every reader of its records goes
through `forms.complete_network_result`.

Two instrument bugs that round found, worth knowing as shapes: a `/*`
inside a `//` comment (`"./Templates/*.html"`) made the two-regex Go
comment stripper blank 580 lines, so the provenance gate reported
declared functions as binary-only (`gosource.strip_comments` is now one
string-aware pass); and an unclosed quote in a page's regex literal
kept `i18n._blank_comments` "inside a string" across lines.  When a
source-reading gate reports something the source plainly contains,
suspect the stripper first.

The paragraph below describes Build_20261028's round.  That build's
`cbdb.exe` and `cbdb.db` are byte-identical to 20261021's; it changed
the page templates (the developers' label review of 2026-10-26/28) and
shipped the binary's own source, which retired the previous round's
stale-source and Group Data findings.  The registry was
refiled from scratch on 2026-10-22, so that 20261021 was
assessed with no carried-over knowledge of what an earlier build did -- and it has since been filled by *this* round, which
is the whole of its intended life: it is emptied again before the next
one.  Do not read it as an inventory of what CBDB-Desktop does wrong --
§ *Every run is a fresh assessment*, taken to its limit at the
maintainer's request.  What was removed is the *expectation*: the previous round's
registry entries and every `xfail` marker that quoted them.  What was
kept is the *detection*: the tests still raise `KnownShippedDefect` on
the exact signatures they check for, so a defect that is still there
reports as an ordinary **failure** with its signature in the message,
and is triaged and re-filed from scratch.  Expect the first run on a new
build to be red, and read every failure as a lead rather than a
regression.

For scale, from the last measured round (2026-09-07 build, cold
restage): ~280 s for the tests, of which the browser tests are ~110 s,
plus ~15 s for `generate_report.py` (most of that is Word starting twice
to write the PDFs).  Every skip says what it could not judge and why -- a discovered
combination with no rows, a file with no non-ASCII text, a switch whose
two positions this data cannot distinguish -- which is also why the
passed/skipped split moves by one or two between runs.

There is no expected-failure count to read any more, and that is
deliberate -- see § *How a defect is recorded, and how one is
tolerated*. A failure is either something to fix, something to file, or
something to agree to leave alone in the waiver table; it is never
something the suite quietly expects.

Of those tests, 420 are generated from the shipped data
(`test_query_matrix.py`, including the switch sweep), 102 from the
pages' own translation tables (`test_translations.py`, 110 since
Build_20261028 translated the Query Builder), and 503 from the
build's own export and control inventories -- see § *Coverage is the
program's job*.  The run's measured endpoint coverage is written to
`artifacts/endpoint_coverage.json`; on Build_20261028,
**104 of 104** endpoints the shipped pages mention were actually
requested, with nothing excused.  ("Mention", not "reach": an endpoint
called only from a function nothing runs is counted too, because
over-demanding is the safe error for a coverage gate; whether each is
really reachable is judged separately, as a finding, by
`test_page_contracts.py`.)  The denominator moves with the build -- 105
on 20260908, 106 on 20260910, 107 on 20260915_2, 105 on 20260916_2 (the
entry and status pickers stopped fetching their code-to-type relations),
still 105 on 20260925, whose deletion of those two uncalled routes
could not move it, and 104 on 20261021, whose Networks page dropped
Rerun Last Query (NET-4), still 104 on Build_20261028 -- so read the artefact rather than this
paragraph for the current run.

That number was not always earned.  It read 105 of 105 for a while
because the denominator was built from what the suite happened to
request; once the gate was made to derive the reachable set from the
shipped pages instead, the same suite measured 91 of 105.  The fourteen
it was missing are driven by `test_cross_form_channel.py` and by the
dependent-picker tests in `test_lookups.py`, and ten of them were one
feature -- the stored-person list, the only channel by which a result
travels from one form to another.  Read that file before adding to it:
the endpoints are individually trivial and collectively are the
feature, which is why driving them one at a time proves almost
nothing.
Enable-state coverage is the honest counterpart: of the 134 controls
that ship disabled on Build_20261028, 69 have a declared precondition
across 22 `PRECONDITIONS` entries (five added for the thirteen the build
newly greys out -- Sub-units, Use XY and the All Places / All Texts
clear buttons until a place or text is chosen -- and Office's three
clear buttons besides), and the other 65 are pinned in
`test_ui_pages.UNDECLARED`, which may only shrink.  A `Precondition` may now carry a `choose` query that picks its
input from the shipped database, so a new declaration needs no
hand-picked code.
Beside it sits the coverage number that says what a dead page costs:
`test_every_button_is_wired_to_a_function_that_exists` checks, for each
of the 204 buttons wired with an inline `onclick`, that the function it
names exists once the page has loaded.  The 44 wired with
`addEventListener` cannot be asked that way -- such a function need
never be global -- and the split is pinned so a build that moved them
would fail rather than quietly shrink the check.

New here?  `README.md` has the three-line setup (install, copy
`.env.example` to `.env`, point `CBDB_DESKTOP_ZIP` at the distribution
zip).  Nothing below works until that is done.

---

## ⛔ ABSOLUTE PROHIBITION: never re-implement the application in Python

The code under test is `Bin/cbdb.exe`. If a test computes what the answer
*should* be by running its own version of the handler's SQL, that test
checks the copy — and the copy will be written by reading the original,
so it will agree with it, including where the original is wrong.

This has been violated twice in this repo and caught both times in
review. Both times the reasoning that led there sounded fine:

1. A search test counted matching rows in `ZZZ_NAMES` with the same two
   `LIKE` clauses the handler uses. It was not merely a copy — it was
   *guaranteed* to agree, because for short patterns SQLite scans that
   very table on both sides. It could only ever confirm the SQL had been
   transcribed correctly.
2. An address test re-ran one of the handler's two inner joins to predict
   how many rows a picker returns. Passing today, and it would have
   raised a false alarm against the handler the day a `c_belongs_to` did
   not resolve.

### What IS allowed as an oracle

| Oracle | Example |
|---|---|
| The HTTP contract | status codes, declared JSON keys, 405 on the wrong verb |
| Agreement between two of the app's own outputs | the export vs. the grid it rendered; kinship's person-count vs. networks' |
| **Base facts** from the shipped DB | `COUNT(*)` of one table; "is this code in `ADDR_CODES`" |
| The Go source read as **data** | the list of registered routes; the `/{page}` map -- **only as good as the claim that it is the binary's source**: on 20261021 it was last build's, and `test_build_provenance.py` is what said so (Build_20261028 ships the binary's own).  Where source and binary disagree, drive the binary |
| Frozen goldens | "the address picker returns 37,180 rows for 29,992 addresses" |
| Internal invariants of one response | every returned row carries a code that was asked for |
| Choosing a cheap **input** from the data | "which entry codes have 2–12 rows" — selects an input, predicts nothing |

### The test that decides

Ask: **would this assertion still be meaningful if the handler were
rewritten from scratch to the same specification?** If yes, it is an
oracle. If it would have to be rewritten alongside the handler, it is a
transcription.

Second test, just as important: **could this assertion fail?** Several
tests here were written, reviewed, and found to be true by construction:

- `count == len(records)` — the Go assigns the count from the slice length.
- `edge endpoints ⊆ node list` — the node list is built *from* the edges.
- `one_code_result ⊆ both_codes_result` — holds when the filter is
  ignored entirely, and when it returns nothing.

The fix for the third was to compare `Counter` of `(person, code)` pairs
for A, B and A+B and assert `a + b == together`, which is false in both
degenerate cases. Look for that shape.

---

## ⭐ Where a defect comes from — and therefore who fixes it

Every defect this suite files carries an **origin**, and it is not a
label for tidiness: it decides who the finding is sent to. The
maintainer of this repo fixes the data problems himself, in the CBDB
source, and does **not** want them going to the CBDB-Desktop
developers. Sending a data problem to a programmer wastes the one
channel this project has, and it also reads as a false accusation about
code that is working correctly.

`ORIGINS` in `tests/cbdb_desktop/defects.py` is the machine-readable
version; the report prints it beside the priority.

| origin | means | fixed by |
|---|---|---|
| `software` | the application: `cbdb.exe`, the Go sources, the page templates, or the database builder's *logic* | the CBDB-Desktop developers |
| `data` | the data arriving from the CBDB (MariaDB) source: a missing row, a dangling reference, a column whose values are not what its name suggests | **the CBDB data team — this repo's maintainer.** Not a programmer's problem |
| `release` | how this particular archive was assembled: a working copy shipped instead of a fresh build, a file not regenerated | whoever builds the distribution |

### The deciding experiment

Always the same one, and it is worth actually running rather than
reasoning about:

> **Would this survive a rebuild of the database from the current CBDB
> source, using this same code?**

If yes, it is in the code. If a clean rebuild makes it disappear, it was
in the data or in the packaging, and no code change would have prevented
it. Two of the six defects in the 2026-09-01 build were settled exactly
this way:

- **The orphaned indexed name** (a name indexed for a person
  `BIOG_MAIN` did not contain) looked like a bug in the name
  derivation. Rebuilding
  `ZZZ_NAMES` from a clean copy made the orphan vanish — every row the
  derivation writes is read out of `BIOG_MAIN` or reached through an
  INNER JOIN against it, so it *cannot* invent an orphan. Origin:
  `data`. The 2026-09-07 build ships zero orphans, as a clean rebuild
  should.
- **The shipped working state** (fourteen scratch tables holding a
  previous session's work) looked like a provisioning bug. It was a working copy sent out
  in place of a built one. Origin: `release`. Nothing was patched, and
  `test_a_fresh_install_starts_with_no_working_state` is now the only
  thing that would notice it happening again — which is the reason to
  keep that test rather than delete it with the defect.

### Where it goes wrong

The trap is a `data` problem that *looks* like `software` because the
application handles it badly.  **The Associations Neo4j export** is
the model: it dies scanning `ADDR_CODES.c_admin_type` into
an integer, and that column has held text in every build — names like
`State` and `Shengshi`, all 30,160 rows. The data is doing nothing
wrong. The code assumed a code where the schema declares
`varchar(255)`. Origin: `software`, and the fix is one `Scan`.

So the question is not "which side is unusual" but the experiment
above: no refresh of the source data will ever make that scan succeed.

---

## ⭐ Coverage is the program's job, not the agent's

The rule the maintainer stated, and the one that shapes this repo:

> **Put repeatable test logic into the program. Do not rely on an agent
> devising a fresh test plan each round.**

A plan an agent writes each time is a plan that covers what that agent
happened to think of. Measured against the build, it was covering 6 of
the 42 file-producing endpoints while every run reported no export
problems. The first run that pressed the other 36 found four defect
families, two of them buttons that answer HTTP 500 on every input and
always have.

So the suite carries **four inventories, each derived from the build
under test, each with a gate that fails when the build grows something
the inventory does not know about**:

| inventory | derived from | gate |
|---|---|---|
| `routes.py` | `Code/*.go` route registrations | `test_routes.py` — every route driven or probed, counts pinned |
| `exports.py` | the same, filtered to file-producing endpoints | `test_exports.py::test_every_export_route_is_driven` |
| `controls.py` | `Templates/*/index.html` buttons and their JS call graphs | `test_zz_controls.py` — every endpoint the shipped pages mention was **actually requested** in this run |
| `discovery.py` | the shipped database's own row counts | `test_query_matrix.py::test_the_discovered_matrix_covers_every_form_and_dimension` |

Six properties make these worth more than a checklist:

1. **They are extracted, not written.** A new export button, a new
   route, a new page appears in the inventory by itself and fails the
   gate until someone declares how to drive it. Nobody has to remember.
2. **Coverage is measured, not claimed.** `CbdbApp.requested` records
   every `(method, path)` the run issues; `test_zz_controls.py` compares
   that record against every endpoint the shipped pages mention and
   writes the number to `artifacts/endpoint_coverage.json`. "We tested
   the exports" is not evidence. A count is.
3. **An empty parametrization is a failure, not a pass.** pytest reports
   "0 tests collected for this parameter" as green. Every generated
   matrix here therefore has a companion test asserting the matrix is
   populated — that is what `test_the_discovered_matrix_covers_every_form
   _and_dimension` is for, and it is not optional decoration.
4. **A coverage gate drives what it counts, or it counts nothing.** If
   a gate reads an inventory from the build and then asks whether
   *something else* exercised each entry, it is making a claim about a
   request made elsewhere — and a claim about a request is falsified by
   editing that request. `test_qbe_grid.py`'s vocabulary gate was
   rewritten until it stopped doing that, and the attempts fall into
   two kinds, both worth recognising.

   **Searching source text.** Grep the module for the criterion, and
   the line carrying the pattern matches it. Narrow to one function's
   source, and its docstring matches. Narrow to a single line of that
   source, and a comment matches. These fail for one reason: **a text
   search cannot distinguish a payload from a mention of one**, and any
   literal written into a search of the file containing the search is
   in that file by the act of searching. Narrowing the haystack makes a
   false credit harder to write by accident and no harder to write on
   purpose.

   **Reading a value the test is supposed to send.** Better, and still
   two things: the gate credits the constant, the test sends whatever
   it sends, and an edit can separate them. A `parametrize` list is
   *sometimes* the exception — but only when the parametrised value is
   itself the request. `@pytest.mark.parametrize("criterion",
   _LIKE_CRITERIA)` with `criteria_text=[criterion]` is safe, because
   there is no state in which the gate credits the value and no test
   sends it. `@pytest.mark.parametrize("operator", list(_OPERATORS))`
   is *not*: the decorator supplies a dict key and the payload is built
   from `_OPERATORS[operator]`, which can be edited away from it. The
   decorator is not the safety; the value being the payload is.

   So: prefer a gate that issues the requests itself, against a cheap
   input, and checks the build **honoured** each token rather than
   merely accepted it — this build answers HTTP 200 to criteria it
   cannot parse, treating it as a bare value, so "accepted" would have passed a
   mis-spelled operator. Where a gate genuinely cannot drive what it
   counts, tie the credit to the object the test *sends*, never to a
   name it mentions.
5. **A gate that can skip itself is not a gate.** The endpoint-coverage
   gate refuses to judge a filtered run, and its first version decided
   "filtered" by comparing pytest's path argument against the literal
   `"tests"` — while `run_tests.ps1` passes an *absolute* path. So the
   gate skipped in every canonical run, two cold runs went green with
   no coverage measured, and the only trace was a missing
   `artifacts/endpoint_coverage.json`. The predicate now has its own
   unit test (`test_the_filter_predicate_recognises_the_canonical_run`)
   because no assertion *inside* a skipping test can catch this. If a
   test can decide not to run, something else has to check that
   decision.
6. **An extractor is tested against an answer written down.** A page
   that *mentions* an endpoint is not a page that can *reach* it: a
   `fetch` inside a function nothing runs is a feature with no way in,
   and a textual survey counts it as called.  Worse, until 20260925
   `controls.py`'s brace matcher read an apostrophe in a comment and a
   quote in a regex literal as strings, so function bodies ran on into
   their neighbours and the call graph credited buttons with endpoints
   they cannot reach -- a whole form's worth, with no symptom but
   coverage that looked good.  It now skips both, and
   `controls.reachable_endpoints` walks from what can actually run:
   buttons, `on...=` handlers, load-time code, listeners registered by
   name, `window.X` callbacks.  What keeps it honest is
   `test_the_reachability_walk_tells_dead_code_from_live`, a page small
   enough to know the answer for.  When an extractor's output looks too
   good, feed it a fixture with the answer written down.

### Inputs come from the data

Never hand-pick a code, a dynasty or a year window. Half the time it
lands on sparse data, the query returns nothing, and the assertions run
against an empty list — a test that proves nothing and looks exactly
like one that passes.

`cbdb_desktop/discovery.py` asks the shipped database which
`(code, dynasty)`, `(code, half-century)` and `(code, address)`
combinations are populated, caches the answer against the database's own
SHA-256, and `test_query_matrix.py` generates one test per combination
(386 of them on this build; `test_query_matrix.py` holds 420 in
all, the rest being the switch sweep and its gates). A data refresh
moves the inputs by itself.

**Choosing an input from the data is not an oracle. Predicting a count
from the data is.** The discovery queries do join a base table to
`BIOG_MAIN`, which is also what a handler does, and the distinction is
exactly this:

- allowed: *"which (entry code, dynasty) pairs have at least 20 rows"* —
  the answer is a request to send. If it is wrong, the test still checks
  what it claims, on a less interesting input.
- forbidden: *"the join says 47 rows, so the form must return 47"* —
  that is the handler's SQL retyped, agreeing with the original wherever
  the original is wrong.

What the matrix asserts instead are properties that hold whatever CBDB
contains and that a handler cannot satisfy by accident: every row
satisfies the filter it was given (ask for dynasty 15, get only dynasty
15; ask for 1000–1049, get no nulls and nothing outside it), narrowing
never adds rows, and two adjacent half-centuries stay disjoint while
their union fits inside the span covering both.

### Vary every adjustable option, and compare against what should have happened

The matrix has two halves, because the forms' controls do.

**Filters with a value** — codes, dynasty, year window, address — are
covered by `discovery.py` feeding `test_query_matrix.py`: observe the
data, classify it by density, sample the populated combinations, drive
each one, and check the properties that must hold (every row satisfies
the filter, narrowing never adds, adjacent windows stay disjoint).

**Filters with a switch** — 26 booleans and modes across the six forms
— are covered by `forms.TOGGLES` feeding
`test_a_switch_changes_the_result_in_the_direction_it_claims`. Each
switch is declared with a **direction** read off the request struct's
own meaning:

| direction | means | example |
|---|---|---|
| `WIDENS` | turning it on can only add rows | `includeSubUnits` |
| `NARROWS` | turning it on can only remove rows | `mainSourceOnly` |
| `DIFFERS` | it changes the result, in no fixed direction | `addressFrame` (person's address vs. the entry's) |

The test runs the query twice, off and on, and checks the direction —
plus a second property that is the one that actually catches a dead
option: **the two results must differ**. A handler that decodes a field
and never uses it satisfies every direction check, in both directions,
for ever.

**A skip here is a lead, not a pass.** When the two results are
identical the test skips, because "the option is ignored" and "this data
has nothing on the other side of it" look the same from one switch. Read
those skips. Five of the Places form's seven category switches skipped
on every input tried, and the way to settle it was not a better input
but a different experiment: **turn all seven off at once.** A user who
selects no categories has asked for nothing, so nothing is the only
defensible answer, and the request needs no special data. That found
the Places form's category substitution in one call.

That is the general shape when a per-option sweep cannot decide:
> find the combination whose *correct* answer is fixed regardless of the
> data, and ask for that.

All-off, all-on, a filter value nothing matches, two disjoint windows —
each has an answer that does not depend on what CBDB contains, which is
what makes it an oracle.

### The browser layer: what only a browser can see

Everything except `test_ui_pages.py` talks HTTP, and that covers what
the server computes and nothing about what the user gets. Four of the
2026-09-07 round's findings lived in that gap, and three of them arrived
as the maintainer's own reports rather than as a test failure. The
*shapes* are what to carry forward, not the ids:

| the server | the user |
|---|---|
| answers every request correctly | a button is grey with its precondition met |
| returns both files, identically, every time | gets one file and is told it got two |
| writes valid UTF-8 | opens it in Excel and sees mojibake |
| applies a documented fallback | gets a category they unticked |

`cbdb_desktop/browser.py` drives the shipped pages in a real Chromium
through Playwright and reports three things a page cannot hide: what it
logged, what it downloaded, and which of its controls are disabled.
`test_ui_pages.py` uses it for the three questions nothing else can ask:

1. **Does every page load without throwing?** A page that raises while
   attaching its handlers leaves every control inert — and every HTTP
   test still passes. The page list is read out of the routing table
   and pinned exactly, because a floor survives a build that stops
   serving four pages.
2. **Is every control that ships disabled enabled by its
   precondition?** `PRECONDITIONS` declares what a user does and what
   that must un-grey; `UNDECLARED` pins the rest, may only shrink, and
   is the honest count of what this file does *not* check.
3. **Does every button's handler exist once the page has loaded?**
   Driven from `controls.inventory`, so it needs no list of its own.
   This is the question that says what the first one *costs*: "the page
   logged an error" and "0 of 37 of this page's functions reach
   `window`" are the same fact, and only the second is a bug report.
   Only the inline-`onclick` buttons can be asked — a listener's
   function need never be global — so the split is pinned.

**A page that loads and does nothing is a whole failure mode**, and it
is worth stating separately because every instinct here points the
wrong way. The server is fine. The HTML is fine. Every HTTP test
passes. The user sees a complete form and presses buttons that do
nothing, with no error, because the function that would have shown one
was discarded with the rest of the block. One stray character does it:
these pages keep all of their behaviour in a single inline `<script>`,
so any syntax error anywhere in it is total. Two checks in two places
(principle 9): `test_page_scripts.py` finds it in the shipped templates
and names the line, needing no browser — which matters, because the
browser test **skips itself when Chromium is absent** and is then not
looking at all.

**A shared picker is a contract nothing links.** Nine popups hand their
result back by calling a function on `window.opener`, and the argument
list is written in two files that no compiler, no test and no type
checks against each other. Change the picker and every page goes on
loading, goes on reporting success, and silently reads `undefined`.
`test_page_contracts.py` gates it in the direction that is never
harmless: a page may declare *fewer* parameters than it is passed —
JavaScript discards extras by design — never more.

Three traps, all paid for:

* **Use `127.0.0.1`, never `localhost`.** A Chromium that resolves the
  name to `::1` against a server bound to IPv4 reports
  `ERR_CONNECTION_REFUSED`, which reads exactly like a broken
  application. `browser.open_page` rewrites it.
* **A headless browser with `accept_downloads=True` is not the user's
  browser.** It saves every file, so Chrome's multiple-download
  permission — the whole blocking half of an earlier round's multi-file
  download finding — never engages.
  Anything that turns on a browser *permission* has to be checked
  another way; for that one, by reading the page's delivery code and
  counting the entries each reply carries (since 20260925, one ZIP).
* **Skip, do not fail, when Chromium is absent.** Playwright downloads
  its own browser and a fresh checkout has none. `browser.available()`
  returns the reason and the tests skip with it; a suite that goes red
  on a missing optional dependency teaches people to ignore it.

### Reproduce it yourself — including your own findings

The rule the maintainer stated, and it applies to a report from him just
as much as to one from you:

> Do not just take my word for it; reproduce it. And not only the one
> problem — find all of them.

Two defects in an earlier round were filed from a mechanism read out of
the source plus the maintainer's observation, and reproducing them
changed what they say:

* **The multi-file download finding.** Driving the real page in
  headless Chromium showed the page attempting two downloads per
  press and the browser accepting
  **both**, on both presses. The count-reporting half is confirmed by
  automation; the blocking half is not reproducible that way. The
  defect's evidence now says which is which, and that is a better bug
  report than the confident version was.
* **The Places category substitution.** The "no categories selected"
  result looked like an ignored switch. Reading `places_form_backend.go:204` showed a
  deliberate fallback, so the defect is not "the switch does nothing"
  but "the page lets you reach a request the backend has to guess at" —
  a different fix, in a different file.

Two mistakes of my own from the same session, in the same spirit:

* I derived `/LookAtPlaces` from the `places/` template directory, got a
  404, and briefly had a "broken page" finding. The route is
  `/LookAtPlace`. `routes.py` exists so that nothing has to guess at the
  build; the test now reads the page list from it.
* I read Chrome's own error page — `chrome-error://chromewebdata/`,
  every element missing, every function undefined — and nearly
  concluded that the Networks form was structurally destroyed. Check
  `location.href` before believing a DOM.

### Every run is a fresh assessment

`defects.py` describes **the build under test**, not the history of the
project. When a defect is fixed, its entry is deleted and its markers
come off in the same commit — it does not become an entry saying "fixed
in 2026-09-07". The git history of that file is the record of what each
build did, and it is a better record than a growing list of resolved
items that nobody re-reads and that makes a reader of the current report
guess which half applies to them.

Corollary, and it has teeth: **never drop a finding because a previous
build called it fixed.** Judge each build on its own run and its own
source. The three dead Networks exports predate every build
this suite has seen; it survived a remediation session aimed at the very
tables it touches, and it would have been reasoned away by anyone
diffing against the last report.

---

## ⭐ What the developers say, and what the labels say

Two inputs arrived on 2026-10-22 that are not the build, and each got
a program rather than a reading.

**The release notes.**  The archive now carries the developers' own
revision notes (Word documents and text files beside the tree).
`release_notes.py` converts them, deterministically and idempotently,
into `docs/release-notes/<archive stem>/` -- one Markdown file per note,
an index, and the originals -- and `run_tests.ps1` runs it after
staging.  Read them before the failures: on 20261021 they explained
most of the 35 (a removed button, a removed export option, a fixed
interference, a data refresh), and that is what turned a red run into
a triage in one pass.  **They are claims, not expectations.**  Every
"fixed" in them is verified against this build like any other lead
(§ *Reproduce it yourself*), and on the same build the notes described
Go changes the shipped `Code/` did not contain -- see
`test_build_provenance.py`.

**The label glossary.**  `docs/labels/FormLabels.xlsx` is CBDB's
English / 简体 / 繁體 label table from the Access front end, the reference
the maintainer asked the three languages to be checked against.
`cbdb_desktop/i18n.py` reads every page's translation table as data and
applies fixed rules (all three present; each Chinese text in its own
script; 繁 and 简 the same word; Chinese and English agree with the
glossary for the page's own Access form; one English label translated
one way across forms), and `test_translations.py` runs them -- per page,
plus a Chromium pass that presses each page's 繁 and 简 buttons and reads
the screen, which is the only way to see a bilingual label hard-coded in
the HTML.  `check_translations.py` writes the full list to
`reports/CBDB_Desktop_Translations.md` / `.xlsx`.  The requirement was
that repeated checks agree, so the inputs are committed, OpenCC (whose
dictionaries decide script) is pinned exactly, and
`test_the_check_gives_the_same_answer_every_time` compares two runs
under different hash seeds byte for byte.  Read
`docs/skills/translation-check.md` before changing a rule or filing a
translation finding -- especially the two innocent explanations it
lists (regional vocabulary, a different concept on another form).
**A Taiwan/mainland vocabulary difference is never a finding** (the
maintainer's ruling, 2026-10-22, on 連結/连接): a pair OpenCC does not
know goes in `docs/labels/regional_terms.tsv`, never into code.  Likewise
a character accepted in a script by ruling (`于` in Traditional, same
day) goes in `docs/labels/accepted_characters.tsv`.

---

## ⭐ Mission-critical landmines

### 1. Never run the application against the staged master

`work/stage/<key>/Data/CBDB.db` is the reference copy. The application
writes shared `ZZ_SCRATCH_*` tables — which queries do so is set out in
§3 — so a single run against the master can make it differ from the
archive and poison every later comparison. Merely opening it in WAL mode
already leaves sidecars behind.

The suite copies it per session (`app_db` fixture, ~0.5 s). If you write
an ad-hoc probe script, copy the database first.

Two guards, and it is worth knowing which is which:

* `sqlite_conn` calls `pytest.fail` if a `-wal` sits beside the master
  (`conftest.py:223`). Fast, but partial: it fails the tests that
  *request that fixture*, not the run; SQLite removes the `-wal` on a
  clean close, so a probe that ran against the master and exited
  tidily slips past it; and it is skipped entirely under
  `CBDB_APP_DIR`.
* `integrity_mismatches()` re-checks `master_db_sha256` on **every**
  cache hit (`staging.py:329`). That is the guard that actually
  notices a modified master, and it restages rather than serving it.

A probe of mine tripped the first one exactly once; the second is what
would have caught it either way.

### 2. No form query applies a LIMIT

There is no server-side cap anywhere. One entry code returned **89 MB of
JSON**. A route-existence check that POSTed `{}` to every endpoint took
**143 seconds** and left the shared scratch tables full of whatever those
probes computed — quietly making every later test order-dependent.

- Existence probes use `PATCH`, a verb no route registers: mux answers
  405 if the path exists and 404 if it does not, and no handler runs.
- Query tests pick filter codes with 2–12 rows in the base table, **and
  then verify against the app that the code returns something** — four of
  five candidate text ids have base rows and produce no result.

### 3. The scratch tables are per form since 2026-09-07 — and still global per *request*

This changed under the suite, and both halves matter.

**What the 2026-09-07 build fixed.** The shared tables behind the
cross-form interference were split into one copy per form: `ZZ_SOCIAL_NETWORK` →
`ZZ_SN_ASSOC` / `ZZ_SN_ASSOC_PAIR` / `ZZ_SN_NETWORK`,
`ZZ_SCRATCH_PEOPLE` → `ZZ_SP_*`, `ZZ_SCRATCH_IMPORT_PEOPLE` →
`ZZ_SIP_*`. So:

- Associations' export is no longer emptied by an Association Pairs,
  Networks or Kinship query. `test_another_form_does_not_empty_the_
  associations_export` drives all three and is an ordinary assertion now.
- **Kinship and Networks no longer share a working list.** They used to
  be two views of one table and always reported the same
  `person-count`; each now has its own `ZZ_SIP_*`. Any fixture that
  "resets the application" by calling one form's clear endpoint leaves
  the others populated — that bit exactly once, and
  `test_stateful_forms.py::WORKING_LIST_RESETS` is the fix.
- Kinship has **no** clear endpoint (its page has no Clear button;
  both list-filling endpoints truncate first). Emptying its list means
  importing an empty one.
- The three old tables still ship, still empty, used by nothing.
  `test_scratch_tables.py::EXPECTED_ORPHANS` pins that, plus five more
  left over from the VBA original.
- `ZZ_STORE_PERSON_ID` is still global and is now the *only* cross-form
  channel. That is the feature: it is how a result travels between forms.

**What it did not fix.** Nothing in a request identifies the tab or the
session it came from, so two browser tabs still share one result — the
developers' own open finding, driven here by `test_sessions.py` and
tolerated in the waiver table. A second *process* is a different matter
since 20260925: `main.go` takes an OS lock on `<db>.lock`
(`instance_lock.go`) and a second copy against the same database
refuses, sending the user to the running one through `<db>.url`.  The
lock is per database file, so the suite's per-session copies are
unaffected -- but **never start a second `CbdbApp` on `app_db` expecting
it to serve**.  Only `test_sessions.py::test_a_second_instance_on_the_
same_database_is_refused` does, to watch it refuse;
`test_two_servers_can_run_side_by_side` used to as well, and passed or
failed by module order until it was moved onto the session server.

**Still true, and still worth not re-learning:**

- `GET /api/browser/person/{id}/kinship` **writes**: it truncates
  `ZZ_KIN_LIST`, `ZZ_KIN_LIST_TMP`, `ZZ_SCRATCH_KIN`, `ZZ_SCRATCH_KINNET`.
  It is the only read-looking endpoint that does.
- Of the six forms that keep no working list (entry, office, status,
  texts, places, associations), only **entry** (`ZZ_SCRATCH_ENTRY`) and
  **associations** (`ZZ_SN_ASSOC`, `ZZ_SP_ASSOC`) write during a query;
  the other four build their result in one SELECT. Do not repeat the
  claim that "every query mutates" — it is wrong, and it sat in a
  docstring here for a while.

`test_scratch_tables.py` is where all of this is asserted rather than
believed: the ownership map is extracted from the shipped Go and pinned,
so a refactor that re-shares a table fails there.

`pytest.ini` sets `-p no:randomly -p no:xdist`. Module order is load
bearing: `test_stateful_forms.py` must run late and `test_zz_controls.py`
must run **last** (it judges the whole run's request record), and one
server over one global namespace cannot be parallelised.

### 4. IndexAddr rewrites real CBDB data

`/api/indexaddr/update` and `/reset` are the only endpoints that write to
`BIOG_MAIN` rather than scratch — 659k rows, and the rebuild is **not
atomic across its two transactions**. `test_index_addr.py` therefore gets
its own `CbdbApp` on its own database copy. Never point those endpoints
at the session database.

### 5. The app opens a browser on startup

`main.go`'s `openBrowser` fires 300 ms after the port is announced and
only *logs* a failure. Launching with `PATH=""` makes `rundll32`
unresolvable, so the window never opens and the app is otherwise
unaffected (its own DLLs load from the loader's search path, not PATH).
`CBDB_SUPPRESS_BROWSER=0` turns this off.

### 6. The port is only knowable from stderr

`-port 0` lets the OS choose. The app prints
`CBDB server started: http://127.0.0.1:<port>` through Go's `log`, i.e.
to **stderr** (`localhost` up to 20260916_2 -- the driver accepts either
loopback spelling, addresses the server by the one it announced, and
`test_app_driver.py` pins which; the first run on 20260925 errored 1153
tests on that one word). The driver must keep draining that pipe for the whole run
or a full buffer stalls the server mid-suite. `CbdbApp` reads it on a
thread and hands the thread its own process handle — reading
`self.process` raced with `stop()` clearing it and lost the app's dying
words exactly when they were needed.

### 7. This box's shell quirks

- The Bash tool mangles backslash escapes inside heredocs. A
  `.\run_tests.ps1` written that way became `.` + newline +
  `un_tests.ps1` in the README; a `re.compile(r"\bZZ_...")` written the
  same way became a literal backspace character (`\x08`), so the pattern
  silently matched nothing and a coverage test reported perfect
  coverage of zero tables. Both cost half an hour. It does not stop at
  `<<EOF`: a *quoted* `<<'EOF'` heredoc feeding `python -` still wrote
  `"\n"` into a source file as a real line break, three times in the
  2026-10-22 session, and `sed 's#...#C:\Users\...#'` read `\U` as GNU
  sed's upper-case operator and wrote `C:SERSHOW612...` into `.env`.
  **Use the Edit/Write tools for anything containing a backslash
  escape** -- for a scripted change, Write the script to a file first --
  and if you must patch through Bash, check afterwards.  Two checks,
  because they catch different damage (a real newline inside a string
  has no control byte, and a control byte inside a string still parses):
  `python -c "import pathlib; [print(p) for p in pathlib.Path('tests').rglob('*.py') if any(c < 9 for c in p.read_bytes())]"`
  and `python -m compileall -q tests`.
- PowerShell 5.1: no `&&`, no ternary. `Invoke-Expression $cmd` returns
  the command's stdout *and* the exit code — pipe to `Out-Host` first, or
  `$code -ne 0` compares an array and is always true.
- **Never `2>&1` a native command in PowerShell 5.1.** It wraps every
  stderr line in a `NativeCommandError`, which with
  `$ErrorActionPreference = "Stop"` aborts the script. `stage.py` prints
  its progress to stderr, so `.\run_tests.ps1 -Restage 2>&1 | Tee-Object`
  fails at staging with a `RemoteException` and no test ever runs.
  Redirect stdout only (`> file`); stderr is captured anyway.
- `Set-StrictMode` makes reading an absent JSON property fatal;
  pytest-json-report omits `failed` entirely when it is zero.

---

## Repo layout

```
tests/cbdb_desktop/     infrastructure only — no *oracle* SQL lives here
  config.py             .env resolution; nothing else reads os.environ
  archives.py           reads a .zip or a .7z distribution as members
  staging.py            content-addressed, crash-safe unpack + integrity
  app.py                launches and drives the real cbdb.exe; records
                        every (method, path) for the coverage gate
  routes.py             reads the routing table out of Code/*.go as DATA
  gosource.py           the two readers of Code/*.go shared by more than
                        one gate: which form a file belongs to, and
                        blanking comments so prose is not read as a use
  forms.py              how to phrase each form's query, export and filters
  exports.py            the export inventory: 54 specs over 42 endpoints
                        (envelope, files)
  controls.py           every button in Templates/, and what it calls
  discovery.py          picks populated inputs out of the shipped database
  i18n.py               reads each page's translation table; the rules
                        that judge English / 繁 / 简 against the glossary
  i18n_report.py        writes the translation report (.md + .xlsx)
  release_notes.py      converts the notes shipped beside the tree
  defects.py            this round's findings, in English and Chinese --
                        read only while its report is written
  waivers.py            the optional CBDB_WAIVERS table: outcomes agreed
                        to leave alone, keyed by test function name
tests/test_*.py         the tests themselves
  test_waivers.py         the waiver table, and the ban on any other
                          way to tolerate a failure
  test_reports.py         the report: reproducible, invents nothing,
                          drops nothing unwaived, prints waivers only on request
  test_zz_controls.py     ...runs LAST: judges the whole run's coverage
reports/generate_report.py   registry + one run → both reports, 3 formats
reports/CBDB_Desktop_Translations.md   the translation check's full list
run_tests.ps1           stage → notes → test → reports, one command
stage.py                stage without running pytest
release_notes.py        notes in the archive → docs/release-notes/<stem>/
check_translations.py   the translation report, without pytest
docs/labels/            FormLabels.xlsx, the label glossary (reference)
docs/release-notes/     one folder per archive: its notes, as Markdown
artifacts/              gitignored: app logs, test_inputs.json,
                        endpoint_coverage.json, waivers_applied.json —
                        a run's measurements
work/                   gitignored: the staged distribution (1.4 GB)
```

The five modules above the registry are the whole of § *Coverage is the
program's job*: four inventories derived from the build, plus the driver
that records what was actually requested. Adding a test that drives
something new by hand, instead of adding it to the inventory that
covers its kind, is how this decays.

---

## Build-test cycle

```powershell
.\run_tests.ps1              # everything: stage, test, both reports
.\run_tests.ps1 -Restage     # discard the cached tree first
.\run_tests.ps1 -Fast        # skip everything needing the running app
python -m pytest tests -q                 # ~9.5 min on Build_20261028
python -m pytest tests -q -m "not slow"   # the same, less the rebuilds
```

`-m "not slow"` deselects 10 tests: the nine index-address ones (each
update is a ~659k-row rebuild) **and**
`test_master_database_is_clean_and_valid`, which is the master's
`PRAGMA quick_check`. Use it while iterating, not to certify a build.

Staging is content-addressed on a SHA-256 of the archive's bytes, and a
**cache hit re-verifies every immutable file** against the archive's
recorded CRCs (~0.1 s) plus a SHA-256 of the database. A tree damaged
after extraction is restaged, not served.

---

## Confirmed defects in the shipped build

**Not listed here, deliberately.**  The registry
(`tests/cbdb_desktop/defects.py`) is emptied before each round -- most
recently on 2026-09-30, for a stateless assessment of this
distribution -- and now holds that assessment's findings.  Read it there, or read the generated reports;
copying the list into this file is what would turn one round's findings
into an expectation the next round starts from.

There is no *inventory* here of what earlier builds did, and that is the
point.  The record is the git history of `defects.py` and of
`reports/CBDB_Desktop_Issues_*.md`; reading it before a fresh round is
exactly what this clearing exists to prevent, because a reader who knows
last round's nine findings looks for those nine.  If you want to know
what an earlier build did *after* forming your own judgement,
`git log -p tests/cbdb_desktop/defects.py` has it.

Be exact about what that forbids, because this file does describe past
defects and has to.  A **checklist** is banned: nothing here may read as
"these are the things to look for in this build".  A past defect used to
teach **method** stays — how an origin was decided, why a landmine is a
landmine, what a reviewer's claim turned out to be worth — because that
is what a context file is for, and losing it costs the next round the
same afternoon twice.  The examples in § *Where a defect comes from* and
§ *Operating principles* are there on that basis; none of them names an
identifier, because an identifier belongs to one round's report and
points at a different finding by the next.

What survived the clearing is every mechanism that finds a defect: the
inventories, the discovered matrix, the browser layer, and each test's
`raise KnownShippedDefect(<the exact signature>)`.  Only the `xfail`
markers and the registry entries came off, so the first run on a new
build reports its findings as **failures**.  Triage each one, verify it
end to end (§ *Reproduce it yourself*), and file it into the empty
registry in both languages -- see
`docs/skills/issue-report-maintainer.md`.

Two things from earlier rounds that are method, not findings, and worth
carrying:

* **Where defects clustered was not a coincidence:** the exports and the
  pages' own JavaScript, which is where most of a user's experience of
  this application actually happens.  Press every export and load every
  page before concluding a build is clean.
* **Never drop a finding because a previous build called it fixed**, and
  equally never re-add one because an earlier report had it.  Both are
  the same mistake: judging this build by the last one.

One piece of *build* knowledge worth keeping, because it changes how a
test must be read rather than asserting anything about a defect: as of
the 2026-09-07 build, `buildCleanRanks` does **not** reject a malformed
index-address ranking, it reinterprets it.  A short array's zero padding
is "not set" rather than address type 0; a repeated address type is
silently folded to its first occurrence instead of rejecting the whole
request; and a gap no longer truncates the ranking, because survivors
are packed to the front.  That is why several tests in
`test_index_addr.py` assert the new behaviour rather than a 400, and why
one (`test_a_short_ranking_is_applied_as_exactly_what_it_named`) asserts
the thing that actually mattered: nothing the request did not name comes
back as a priority.  Read it before touching that file.

`test_defect_registry.py` is what keeps a filed entry honest -- it
checks that every `source` reference still resolves in the staged build,
that both languages are filled in, and that the named tests exist.  With
an empty registry it collects one test and reports the rest as an empty
parameter set, which pytest prints as a skip; that is the correct
reading of "there is nothing to check yet", and those skips should come
back as tests the moment a defect is filed.  Do not paraphrase a title
when you file one: "an Association Pairs query" and "an 8-slot ranking"
were both wrong in an earlier round, and a wrong title in a report costs
the whole report its credibility.

**Things that look like defects and are not** — check before filing.
Each of these was investigated and left alone; the reasoning is in the
named test, and re-deriving it costs an hour.

- `/api/addresses` returns 37,180 rows for 29,992 addresses. The handler
  inner-joins `ADDR_BELONGS_DATA`; each row carries its own year range.
- `/api/indexaddr/codes` returns 20 rows while `/rankings` returns 22.
  Deliberate as of 2026-09-07: `[Missing Data]` (-1) and `unknown` (0)
  are real `BIOG_ADDR_CODES` rows and not valid choices, and offering a
  value the backend must discard is what installed the bogus rank in
  a ranking sent with fewer slots than the form offers. The contract is
  now inclusion in each
  direction, not
  equality — see `test_the_dropdown_offers_only_address_types_that_can_
  be_ranked`.
- A duplicate address type behind a disabled slot is accepted and
  ignored. It used to be safe by coincidence (all three functions that
  walked the array stopped at the first gap); it is now safe on purpose
  (`buildCleanRanks` drops repeats before any of them runs). Same
  observable result, which is why the test did not change.
- `ZZ_KIN_LIST_TMP` is declared with 3 columns in the Networks backend
  and 33 in the Kinship backend. Latent, not live: the table ships with
  all 33 and `CREATE TABLE IF NOT EXISTS` is a no-op, so nothing is
  broken today. It would bite on the first database that did not
  already have the table. Pinned in `test_scratch_tables.py`, worth
  mentioning to the developers, not worth a P-band in a report of
  things users can see.
- A form query with **nothing selected** is refused with HTTP 400 by
  five of the six forms since 20260925 (`test_form_queries.py::
  test_a_query_with_nothing_selected_is_refused`); on Places it still
  returns the whole table with no LIMIT, as every form did before
  (264,775 rows on Entry, 20260916_2). So "All Offices" now means every
  office *within a place*,
  on page and server alike, and is not a defect. Do not construct
  "export nothing" that way — use a code no table contains
  (`test_exports.py::_NO_SUCH_CODE`).
- The export envelopes are inconsistent — `{status, files}` on seven
  forms, `{files}` on two, a bare `{name, url}` for every SNA export,
  and a raw file stream for six of the GIS exports. Nobody chose that,
  and it is pinned per endpoint in `exports.py` rather than filed,
  because on most forms no user can see it. A form that *changed* which
  one it answers with would break its own page, and that is what the pin
  catches.

  **Amended 2026-09-10, and this is the shape of the correction rather
  than an exception to the rule.** The ruling above turned on "no user
  can see it", and it was never checked against the pages — only against
  the handlers, which agree with themselves. One page does not agree with
  its handlers: Association Pairs throws unless the reply carries
  `status === 'ok'`, so on that form the bare `{name, url}` is four
  export buttons that report an error on exports that succeeded, and it
  is filed. (No identifier here on purpose: the number belongs to one
  round's report and would point at something else by the next.) The pin
  in `exports.py` still
  stands for the other forms and still describes what they answer with;
  what changed is that a *page* now has to be read before "no user can
  see it" may be said. The old ruling's last sentence had the answer in
  it — "a form that changed which one it answers with would break its
  own page" — and nobody had asked whether a form already had.
- Every page still clicks one download per entry of a reply's `files`
  list. Since 20260925 every multi-file export answers with **one**
  entry, a ZIP (`zipToDataURL`), so each loop runs once and the
  multi-download problem is gone from the server side. `exports.py`
  pins each bundle's name (`ExportSpec.bundle`) and every reader opens
  it (`delivered_files`, `unzip_bundle`); a ZIP stamps members with the
  time they were written, so compare members, never bundles.
  `test_no_page_asks_the_browser_for_more_than_one_download` presses
  every multi-file export itself to establish the one entry.

---

## ⭐ A finding is not finished until a test would find it again

**Every defect this project reports must be detected by test code, and
the test is written before the finding is filed — not after, and not
instead.** A defect established by reading the source, by a one-off
probe, or by driving the app by hand is a *lead*. It becomes a finding
when a test in this suite fails on it, on its own, in an ordinary run.

The reason is the stateless round. `defects.py` is emptied between
rounds on purpose (§ *Every run is a fresh assessment*), so the registry
cannot be what remembers. If the only record of a problem is prose in an
entry, then clearing the registry deletes the knowledge, the next round
starts from nothing, and a defect that was found once is found again by
luck or not at all. The test code is the memory. The registry is this
round's letter to the maintainers.

What that requires, concretely:

1. **Write the test first, and watch it fail.** A test added after the
   entry tends to be written to match the entry rather than the build,
   and it is easy to write one that passes for the wrong reason. Make it
   fail, read the failure, *then* write the entry from what the failure
   says.
2. **Name the test in the entry's `tests=`.** Both directions matter.
   An entry with no test is a claim nothing checks. A failing test no
   entry names shows up in the report's *unclassified* table, which is
   the right place for something nobody has triaged yet and the wrong
   place for something you already understood — see the gate below.
3. **Make the failure message self-sufficient.** Assume the reader has
   no registry, no report, and no memory of this round. The message has
   to carry the measurement, the mechanism, and enough of the input to
   reproduce it. `assert x == y` teaches the next round nothing.
4. **Generalise where the defect has a species.** If a form has it, ask
   whether the other five do, and drive the question at all six from an
   inventory rather than testing the one you happened to find. Several
   of this round's findings came from exactly that step, not from the
   original lead.

This is checked, not merely asked for.
`test_reports.py::test_every_finding_this_run_raises_is_accounted_for`
fails when a test raises `KnownShippedDefect` and neither an entry nor a
waiver names it. Note what it keys on: the exception, not the failure.
An ordinary assertion failure is also unfiled and also wants reading,
but it is a pin that moved or a test somebody broke, and answering that
with "file it in `defects.py`" would send the reader the wrong way.

That gate exists because the property drifted in the 2026-09-08 round.
Two tests raised findings that no entry named, and the report said so:
`test_a_filter_the_places_handler_offers_has_a_control_that_can_set_it`
and `test_the_place_search_helper_finds_the_places_the_table_holds` are
both in the *unclassified* table of the report committed as `abbbd2f`.
Honest, and the wrong place for either of them. (The citation is to
that commit and not to "the committed report", because regenerating
the report is what closes the gap — the current one has no unclassified
rows, which is the point.)

They were adrift for different reasons, and the gap-shaped one is the
`place-search` scan. Its diagnosis already existed and was thorough —
the entry on the Neo4j export's `c_admin_type` scan explains the whole
mechanism — and the test that demonstrates it was named by nothing. So
clearing the registry would have deleted a diagnosis somebody had
already done, and the next round would have paid for it twice. The
Places `filterBac` control had neither prose nor a naming entry: found
during a sweep, left on the failure list.

Two habits follow, and only the first is checked. When you write a test
that raises a finding, name it in an entry in the same edit — the gate
enforces that much. And when you add a test to an entry that already
exists, add the finding to that entry's *prose* too, and re-read any
count the entry states: nothing checks the sentence against the test
list, so an entry can name six tests while its summary still says five.

---

## ⭐ How a defect is recorded, and how one is tolerated

Two different things, deliberately in two different places, and neither
of them is a marker next to a test.

### Found: the test says which failure it found

```python
def test_...:
    ...
    if <the exact known signature>:
        raise KnownShippedDefect("<the signature, in the message>")
    assert <what should happen>
```

`KnownShippedDefect` is an `AssertionError`, so this **fails**. That is
the point: the suite reports what the build does, and a finding stays a
failure until somebody fixes it or somebody agrees to leave it. What the
`raise` buys over a bare `assert` is the message -- the exact signature
that was recognised, so triage starts from "this is the known shape"
rather than from a diff of two numbers.

There is no `xfail` anywhere in this suite, and
`test_waivers.py::test_no_test_file_expects_a_failure_of_its_own` reads
every test module's syntax tree to keep it that way. The reason is worth
stating, because the marker model is what this repo used until
2026-09-08 and it fails in a specific way: a marker quotes a registry
entry, the registry entry survives into the next round, and from then on
the suite measures the registry rather than the build. The first agent
to assess a new distribution starts by reading nine findings and looks
for those nine.

### Filed: the registry, for as long as it takes to write the report

`tests/cbdb_desktop/defects.py` holds one round's findings while that
round writes its report, in both languages, each entry citing where it
lives in the build and which tests demonstrate it.
`reports/generate_report.py` renders it plus that run's JSON; the next
round starts empty. Nothing else reads it, and
`test_waivers.py::test_the_registry_is_not_wired_into_any_expectation`
enforces that: no test module may import anything from the registry but
`KnownShippedDefect`. `test_defect_registry.py` keeps a filed entry
honest -- the sources it cites resolve in the staged build, both
languages are filled in, the tests it names exist -- and
`test_reports.py` keeps the report honest about the registry: rendered
twice it is byte-identical, it names no issue the registry does not
hold, it drops none that was not waived, and it leaves waived issues and the waiver table out unless `--include-waived` asks for them.

See `docs/skills/issue-report-maintainer.md` before adding or changing
an entry.

### Tolerated: the waiver table, keyed by the program's own names

Some findings are negotiated rather than fixed -- "yes, that is wrong;
for our readers it does not matter this year". That is legitimate, and
it is the one thing that has to persist across rounds, so it lives in a
table **outside** the suite, at `CBDB_WAIVERS` — pointed by
`.env.example` at this repo's own committed `waivers.toml`, so a fresh
checkout judges the build the way the maintainer does:

```toml
[test_an_export_produces_a_well_formed_file]
params    = ["entry:kml", "places:kml"]
reason    = "Agreed 2026-09-10: the KML preamble is cosmetic for us."
reason_zh = "2026-09-10 協商：KML 檔頭對我們的使用者只是外觀問題。"
agreed_by = "maintainer"
agreed_on = 2026-09-10
expires   = 2026-12-01          # optional; past it, the run goes red
```

**The key is a test function's name, plus the parametrisation ids it
ran with, and that is not a convenience.** It is the only address that
survives a stateless round: an id of our own -- `W-001`, or one of the
`CBDB-D-0NN` numbers a round assigns -- is given out while one report
is written and points at nothing the next time the table is read, or
worse, at whatever the next round gave that number to. A function name is part of the program; rename
or delete the test and the table stops matching and says so, which is
exactly the failure mode a waiver list must have. (Quote the key when it
carries a module: `["test_exports.py::test_x"]`.)

The rest of the design, in one place -- `tests/cbdb_desktop/waivers.py`:

| | |
|---|---|
| `mode = "tolerate"` (default) | the test still runs; a failure becomes a **strict** xfail, so the waived thing going away is reported and the waiver gets retired. A waiver is not a way to stop measuring |
| `mode = "skip"` | the test does not run. Costs coverage: a skipped test issues no requests, so `test_zz_controls.py` may fail *because* of the waiver -- correctly. Needs a `note` saying why `tolerate` would not do |
| `raises = "KnownShippedDefect"` | narrows the tolerance to the recognised signature, so an unrelated crash of the same test still fails. The only value allowed |
| unset `CBDB_WAIVERS` | no waivers at all. Comment the line out of `.env` to see what a build really does, with nothing tolerated |
| set but missing or malformed | the run stops. A table that silently fails to load would quietly re-expose everything in it, with the run looking normal |
| a waiver matching nothing | `test_waivers.py` fails, naming the collected ids it could not match. A mistyped waiver un-waives what it meant to cover, and the failure then reads as a fresh regression |
| every applied waiver | recorded in `artifacts/waivers_applied.json`, and **left out of both reports** by default -- the waiver table, and any filed issue every one of whose tests was waived (the maintainer's ruling of 2026-10-01). `run_tests.ps1 -IncludeWaived` / `generate_report.py --include-waived` prints both, with the reason, who agreed and when. Nothing is tolerated unrecorded |

## Standard workflow after a new distribution zip

```powershell
# 1. Point .env at the new archive
#    CBDB_DESKTOP_ZIP=...\cbdb-desktop_<new date>.zip

# 2. Run everything.  Staging notices the new fingerprint by itself,
#    and the notes shipped beside the tree land in
#    docs/release-notes/<archive stem>/.
.\run_tests.ps1

# 3. Read docs/release-notes/<archive stem>/ -- what the developers
#    say changed -- then the failures, in this order:
#    - A test that raised KnownShippedDefect last round and passes now
#               → a defect was fixed.  Confirm, then retire its registry
#               entry.  (XPASS means a waiver outlived what it waived.)
#    - FAILED on a pinned count (140 routes, 1390 QBE columns, 37,180
#               addresses, the form-template set) → the build changed
#               shape.  Decide whether that is intended, then update the
#               pin in the same commit as the reason.
#    - FAILED anywhere else → a new regression, or a new defect.

# 4. New defect?  Verify it end to end BEFORE filing (see the skill),
#    add it to defects.py in both languages, rerun.  Do NOT mark it
#    xfail -- see § the ban on any other way to tolerate a failure; a
#    filed defect stays a red FAILED until it is fixed or waived.

#    Translation findings: read reports/CBDB_Desktop_Translations.md
#    and docs/skills/translation-check.md before filing.
#
# 5. Commit the regenerated reports/*.md and docs/release-notes/ alongside
#    the code.
```

---

## Operating principles

These are the ones that actually bit during this project.

1. **Send every increment through review before moving on.** Agents
   first, then `codex exec --dangerously-bypass-approvals-and-sandbox`,
   until neither has a serious finding. This caught a 7.5 GB temp leak, a
   transcription, and several oracles that were true by construction.
2. **Mutation-test the infrastructure.** Break `staging.py` on purpose
   and see whether the suite notices. Nine deliberate breaks were tried;
   **six survived** the first version of the tests.
3. **Verify a defect before writing it down.** For the unbuilt name
   index, the decisive experiment was running the rebuild on a copy
   and re-testing
   through the same binary. Do the equivalent every time, and try hard to
   find the innocent explanation first.
4. **A reviewer's claim is a hypothesis.** One review said the IndexAddr
   duplicate check had a hole. Reading two more call sites showed it did
   not. Another said an 8-element ranks array would be applied — that
   one was real: a ranking sent with fewer slots than the form offers
   had the rest filled from whatever was there before.
5. **Pin exactly, not with a floor.** `>= 10 forms` survives a build that
   drops four of them. Every count in this suite is exact, and a
   legitimate change is expected to fail a test and be read.
6. **Say what a test actually proves.** Four of the six export
   comparisons here only check that JSON field names still line up. The
   docstrings say so. A docstring that overstates is worse than none.
7. **Write the check into the program, not into the plan.** If you find
   yourself deciding *which* buttons to press, *which* codes to use or
   *which* endpoints matter, stop: that decision belongs in an
   inventory the next run inherits. An agent's judgement is the part
   that does not survive to the next build. See § *Coverage is the
   program's job*.
8. **Prefer the check that needs no query.** An unclosed XML
   declaration and a column that does not exist are both findable by
   reading the shipped source, and both have a test
   that does exactly that alongside the one that drives the endpoint.
   A defect that cannot depend on data should not need data to find,
   and a source-level test says *where* the fix goes.
9. **Two checks in two places beat one.** The developers shipped
   `Code/qbe_schema_test.go` against the Query Builder offering a
   column the database lacks — a correct check, using
   `PRAGMA table_info`, that would have caught what their other
   verification missed — and it skips itself unless run from the
   project root, so it never ran. Independent duplication is cheap
   insurance; a check that can silently skip is not a check.

---

## Skills

`docs/skills/` — read the relevant one before starting:

| Skill | Read it before |
|---|---|
| `cbdb-desktop-probe.md` | driving the real binary, or writing a probe script |
| `oracle-discipline.md` | writing or reviewing any assertion |
| `coverage-inventories.md` | adding coverage of anything — an endpoint, a button, a filter |
| `issue-report-maintainer.md` | adding, changing or retiring a defect, or waiving one |
| `translation-check.md` | touching the translation rules or the glossary, or filing a translation finding |
| `programmer-self-review-template.md` | reporting any change back |

---

## Memory

Anything true only of one person's machine -- local paths, personal
preferences -- lives in the assistant's own memory directory, not here.

§7 is the deliberate exception: those quirks belong to *Windows plus
this harness*, not to one laptop, and every agent working on this repo
will hit them. Anything else that is genuinely machine-specific should
not be added to this file.
