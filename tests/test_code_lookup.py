"""The Code Tables Look-up form: what it lists, shows, finds and exports.

New in Build_20261221 (``code_lookup_backend.go``, ``/LookAtCodeTables``),
and mentioned in none of the notes shipped with it.  The form lists
CBDB's code tables, shows one at a time 500 rows to a page with a
search box, and exports every table to one Excel workbook.

Every oracle here is one the AGENTS.md table allows:

* **base facts** -- ``COUNT(*)`` of one table, which is what a code
  table's row count *is*; no handler SQL is retyped, and the one table
  the form joins (``SOCIAL_INSTITUTION_CODES``) is held to the same
  count, because a join that multiplied a code's rows would list it
  twice;
* **agreement between the app's own outputs** -- the list's counts,
  the data endpoint's totals, the pages walked one by one, and the
  workbook's sheets must all say the same thing;
* **internal invariants** -- every row a search returns contains what
  was searched for, in the column the search says it used.

Inputs are chosen from the data: the tables come from the build's own
list, and each search term is read off that table's first row.
"""
from __future__ import annotations

import io
import re
import sqlite3
import xml.etree.ElementTree as ElementTree
import zipfile
from collections import Counter

import pytest

from cbdb_desktop.app import CbdbApp
from cbdb_desktop.exports import STANDALONE_EXPORTS, XLSX

pytestmark = pytest.mark.app

#: The form's page size (``codeLookupPageSize``) and the most a request
#: may ask for (``codeLookupMaxLimit``), as the backend declares them.
PAGE_SIZE = 500
MAX_LIMIT = 5000

#: How many code tables the form offers on Build_20261221.  Exact
#: (operating principle 5): a table dropped from the list must fail here.
EXPECTED_TABLES = 34

_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = ("{http://schemas.openxmlformats.org/officeDocument/2006/"
        "relationships}id")


@pytest.fixture(scope="module")
def tables(app: CbdbApp) -> list[dict]:
    listed = app.json("GET", "/api/codetables/list")
    assert len(listed) == EXPECTED_TABLES, [t["name"] for t in listed]
    return listed


def _data(app: CbdbApp, table: str, **params) -> dict:
    return app.json("GET", "/api/codetables/data",
                    params=dict(table=table, **params))


# ---------------------------------------------------------------------------
# the list
# ---------------------------------------------------------------------------

def test_every_listed_table_is_readable_and_counted_as_the_database_holds_it(
        tables: list[dict], sqlite_conn: sqlite3.Connection):
    """Each table the form offers exists, and its count is its row count.

    ``missing`` is the backend's own flag for a table it could not read
    -- a list entry that opens onto nothing.  The count is checked
    against ``COUNT(*)`` of the table itself: a base fact, which for the
    one table the form joins also says the join added no rows.
    """
    names = [t["name"] for t in tables]
    assert len(set(names)) == len(names), Counter(names).most_common(3)
    missing = [t["name"] for t in tables if t["missing"]]
    assert not missing, (
        f"the form lists {missing}, which it cannot read in the shipped "
        "database: a user who picks one sees an error")

    wrong = {}
    for table in tables:
        (held,) = sqlite_conn.execute(
            f'SELECT COUNT(*) FROM "{table["name"]}"').fetchone()
        if table["count"] != held:
            wrong[table["name"]] = (table["count"], held)
    assert not wrong, (
        f"the list's row counts differ from the tables' own: "
        f"{{table: (listed, held)}} = {wrong}")


def test_an_unknown_table_is_refused_not_failed(app: CbdbApp):
    """The table name comes from the browser; one not in the list is 400."""
    response = app.get("/api/codetables/data",
                       params={"table": "BIOG_MAIN"})
    assert response.status_code == 400, (
        f"asking the code-table endpoint for BIOG_MAIN, which is not a code "
        f"table, answered HTTP {response.status_code}: "
        f"{response.text[:200]!r}")
    assert response.json().get("error"), response.text[:200]


# ---------------------------------------------------------------------------
# one table: pages, sort
# ---------------------------------------------------------------------------

def test_the_whole_table_arrives_page_by_page_and_agrees_with_the_list(
        app: CbdbApp, tables: list[dict]):
    """Walk every table 500 rows at a time: the total, and no row twice.

    Three of the app's own answers: the list's count, each page's
    ``total``, and the rows the pages deliver.  For a table that fits in
    one maximal request the walk must also equal that request, row for
    row, which is what says the pages neither skip nor repeat.
    """
    disagreements = []
    for table in tables:
        name, count = table["name"], table["count"]
        walked, offset = [], 0
        while True:
            page = _data(app, name, offset=offset)
            assert page["total"] == count, (
                f"{name}: the list says {count} rows, a page says "
                f"{page['total']}")
            assert len(page["rows"]) == min(PAGE_SIZE, max(count - offset, 0))
            walked += page["rows"]
            offset += PAGE_SIZE
            if offset >= count:
                break
        if len(walked) != count:
            disagreements.append((name, count, len(walked)))
            continue
        if PAGE_SIZE < count <= MAX_LIMIT:
            whole = _data(app, name, limit=MAX_LIMIT)["rows"]
            if whole != walked:
                disagreements.append((name, "pages differ from one request"))
    assert not disagreements, disagreements


def test_a_limit_above_the_maximum_is_capped(app: CbdbApp, tables):
    biggest = max(tables, key=lambda t: t["count"])
    assert biggest["count"] > MAX_LIMIT, (
        f"no code table is larger than {MAX_LIMIT} rows, so the cap "
        "cannot be observed on this data")
    page = _data(app, biggest["name"], limit=MAX_LIMIT * 10)
    assert len(page["rows"]) == MAX_LIMIT, len(page["rows"])


def test_a_sort_the_table_does_not_have_is_ignored_not_executed(
        app: CbdbApp, tables):
    """The sort column is matched against the table's columns, not pasted."""
    name = tables[0]["name"]
    page = _data(app, name, sort="1; DROP TABLE x", dir="desc", limit=3)
    assert page["sort"] == "" and page["desc"] is False, (
        page["sort"], page["desc"])


def test_sorting_by_the_code_orders_the_whole_table(app: CbdbApp, tables):
    """Ascending and descending by the code column, over every row.

    Numeric codes only, so the order of the returned values is
    checkable without knowing a collation; a table that fits in one
    maximal request, so "every row" is one response.
    """
    checked = 0
    for table in tables:
        if not (1 < table["count"] <= MAX_LIMIT):
            continue
        first = _data(app, table["name"], limit=1)
        if first["code_is_text"]:
            continue
        code = first["columns"].index(first["code_col"])
        unsorted = Counter(map(repr, _data(app, table["name"],
                                           limit=MAX_LIMIT)["rows"]))
        for direction in ("asc", "desc"):
            page = _data(app, table["name"], limit=MAX_LIMIT,
                         sort=first["code_col"], dir=direction)
            values = [row[code] if row[code] is not None else float("-inf")
                      for row in page["rows"]]
            assert values == sorted(values, reverse=direction == "desc"), (
                f"{table['name']} sorted {direction} by {first['code_col']} "
                "is out of order")
            assert Counter(map(repr, page["rows"])) == unsorted, (
                f"sorting {table['name']} changed which rows it holds")
        checked += 1
    assert checked, "no table with a numeric code fits in one request"


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------

_HAN = re.compile(r"[\u3400-\u9fff]+")


def _first_text(page: dict, column: str, *, han: bool = False) -> str | None:
    """The first non-blank value in ``column``; with ``han``, its first
    run of Chinese characters (a table's first row is often
    ``[Missing Data]`` in every column, Chinese included)."""
    index = page["columns"].index(column)
    for row in page["rows"]:
        value = row[index]
        if not isinstance(value, str) or not value.strip():
            continue
        if not han:
            return value.strip()
        run = _HAN.search(value)
        if run:
            return run.group()
    return None


def test_every_search_returns_only_rows_that_match_it(app: CbdbApp, tables):
    """Search each table by a code, a Chinese text and an English text.

    Each term is read off the table's own first rows (an input), and
    the oracle is the response: every row it returns must contain the
    term in the column ``search_mode`` names, and the answer may not be
    empty, since the term was read off one of the table's rows.  The three modes are the form's own
    hint: a whole number searches the code, Chinese searches the
    Chinese column, anything else the English / pinyin column.
    """
    problems: list[str] = []
    modes = Counter()
    for table in tables:
        if table["count"] == 0:
            continue
        sample = _data(app, table["name"], limit=50)
        cols = sample["columns"]
        terms = []
        chn = _first_text(sample, sample["chn_col"], han=True)
        if chn:
            terms.append(("chinese", chn[:2], sample["chn_col"]))
        text = _first_text(sample, sample["text_col"])
        if text and not re.search(r"[㐀-鿿]", text):
            terms.append(("text", text.split()[0][:6], sample["text_col"]))
        if not sample["code_is_text"]:
            value = sample["rows"][0][cols.index(sample["code_col"])]
            if isinstance(value, int):
                terms.append(("code", str(value), sample["code_col"]))
        for mode, term, column in terms:
            found = _data(app, table["name"], q=term, limit=MAX_LIMIT)
            index = cols.index(column)
            if found["search_mode"] != mode:
                problems.append(f"{table['name']} {term!r}: searched as "
                                f"{found['search_mode']}, not {mode}")
                continue
            modes[mode] += 1
            for row in found["rows"]:
                cell = row[index]
                if mode == "code":
                    ok = str(cell) == term
                elif mode == "text" and sample["code_is_text"]:
                    code = row[cols.index(sample["code_col"])]
                    ok = any(term.lower() in str(v).lower()
                             for v in (cell, code))
                else:
                    ok = term.lower() in str(cell).lower()
                if not ok:
                    problems.append(f"{table['name']} {mode} {term!r}: "
                                    f"row with {column}={cell!r}")
                    break
            if not found["rows"]:
                problems.append(f"{table['name']} {mode} {term!r}: found "
                                "nothing, though the term was read off a row")
    assert not problems, "\n".join(problems[:20])
    assert set(modes) == {"code", "chinese", "text"}, modes


@pytest.mark.parametrize("term", ["%", "_", "\\"])
def test_a_wildcard_character_is_searched_for_literally(
        app: CbdbApp, tables, term: str):
    """``%`` and ``_`` are LIKE wildcards; searched for, they mean themselves.

    Unescaped, ``%`` matches every row and ``_`` every non-empty one.
    The oracle needs no data: whatever comes back must contain the
    character.
    """
    for table in tables:
        page = _data(app, table["name"], q=term, limit=MAX_LIMIT)
        index = page["columns"].index(page["text_col"])
        codes = page["columns"].index(page["code_col"])
        leaked = [row for row in page["rows"]
                  if term not in str(row[index])
                  and not (page["code_is_text"] and term in str(row[codes]))]
        assert not leaked, (
            f"searching {table['name']} for {term!r} returned "
            f"{len(leaked)} row(s) without it, e.g. {leaked[:2]}")


# ---------------------------------------------------------------------------
# the codebook
# ---------------------------------------------------------------------------

def _sheet_rows(book: zipfile.ZipFile, target: str) -> list[ElementTree.Element]:
    root = ElementTree.fromstring(book.read(target))
    return root.findall(f"{_MAIN}sheetData/{_MAIN}row")


@pytest.mark.parametrize("path", sorted(STANDALONE_EXPORTS))
def test_the_codebook_holds_every_table_the_form_lists(
        app: CbdbApp, tables, path: str):
    """The workbook against the list: one sheet per table, every row.

    Driven from ``exports.STANDALONE_EXPORTS``, which is how the export
    gate counts this endpoint as covered -- the path the gate credits is
    the path this test requests.  The oracle is the list endpoint: the
    workbook's sheets are Contents followed by the listed tables in the
    listed order, each sheet holds a header plus exactly the listed
    count, the Contents sheet states the same counts, and every
    hyperlink on it points at a sheet the workbook has.
    """
    assert STANDALONE_EXPORTS[path] == XLSX
    response = app.get(path)
    assert response.status_code == 200, response.text[:300]
    disposition = response.headers.get("Content-Disposition", "")
    assert re.search(r'attachment; filename="CBDB_Codebook_\d{4}-\d\d-\d\d'
                     r'\.xlsx"', disposition), disposition

    book = zipfile.ZipFile(io.BytesIO(response.content))
    assert book.testzip() is None
    workbook = ElementTree.fromstring(book.read("xl/workbook.xml"))
    sheets = [(s.get("name"), s.get(_REL))
              for s in workbook.iter(f"{_MAIN}sheet")]
    rels = ElementTree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): "xl/" + r.get("Target").lstrip("/").removeprefix("xl/")
              for r in rels}

    assert [name for name, _ in sheets] == \
        ["Contents"] + [t["name"] for t in tables], [n for n, _ in sheets]

    wrong = {}
    for (name, rid), table in zip(sheets[1:], tables):
        rows = len(_sheet_rows(book, target[rid])) - 1      # less the header
        if rows != table["count"]:
            wrong[name] = (rows, table["count"])
    assert not wrong, (
        f"sheets whose row count differs from the list's: "
        f"{{sheet: (in workbook, listed)}} = {wrong}")

    contents_target = target[sheets[0][1]]
    contents = ElementTree.fromstring(book.read(contents_target))
    stated = {}
    for row in contents.findall(f"{_MAIN}sheetData/{_MAIN}row")[1:]:
        cells = {re.sub(r"\d", "", c.get("r")): c
                 for c in row.findall(f"{_MAIN}c")}
        if "A" in cells and "C" in cells:
            name = "".join(cells["A"].itertext())
            stated[name] = int("".join(cells["C"].itertext()))
    assert stated == {t["name"]: t["count"] for t in tables}, stated

    links = [h.get("location", "") for h in contents.iter(f"{_MAIN}hyperlink")]
    sheet_names = {name for name, _ in sheets}
    dangling = [link for link in links
                if link.split("!")[0].strip("'") not in sheet_names]
    assert len(links) == len(tables) and not dangling, (len(links), dangling)
