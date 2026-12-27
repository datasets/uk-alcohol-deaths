#!/usr/bin/env python3
"""Alcohol-specific deaths in the UK, from the Office for National Statistics (standard library only).

python3 scripts/build.py            fetch the newest workbook into archive/ and build data/
python3 scripts/build.py --offline  rebuild from archive/
"""
import csv, datetime, hashlib, json, re, sys, time, urllib.request, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; RAW = ROOT / "archive" / "alcohol-deaths.xlsx"
PAGE = "https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/alcoholspecificdeathsintheuk"
UA = {"User-Agent": "DataHub (+https://datahub.io)"}
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"; REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: return r.read()
        except OSError:
            if i == 3: raise
            time.sleep(15 * (i + 1))

def fetch():
    """The dataset page lists the newest workbook first."""
    link = re.search(r'href="(/file\?uri=[^"]+\.xlsx)"', get(PAGE).decode("utf-8", "replace")); assert link, "no workbook on the ONS page"
    url = "https://www.ons.gov.uk" + link[1]; raw = get(url); assert raw[:2] == b"PK", "not a workbook"
    RAW.write_bytes(raw)
    (ROOT / "archive" / "sources.json").write_text(json.dumps({"page": PAGE, "url": url, "retrieved": datetime.date.today().isoformat(), "sha256": hashlib.sha256(raw).hexdigest()}, indent=2) + "\n")

def sheets(path):
    """{sheet name: rows of cell text}, standard library only."""
    z = zipfile.ZipFile(path); text = lambda e: "".join(t.text or "" for t in e.iter(N + "t"))
    shared = [text(s) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rel = {r.get("Id"): r.get("Target").lstrip("/") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}; out = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).iter(N + "sheet"):
        t = rel[s.get(REL)]; rows = out[s.get("name")] = []
        for r in ET.fromstring(z.read(t if t.startswith("xl/") else "xl/" + t)).iter(N + "row"):
            row = []
            for c in r.iter(N + "c"):
                col = 0
                for ch in re.match("[A-Z]+", c.get("r"))[0]: col = col * 26 + ord(ch) - 64
                v = c.find(N + "v"); row += [""] * (col - len(row))
                row[col - 1] = re.sub(r"\s+", " ", text(c) if c.get("t") == "inlineStr" else "" if v is None else shared[int(v.text)] if c.get("t") == "s" else v.text or "").strip()
            rows.append(row)
    return out

def num(v):
    """A figure to one decimal place; blank where ONS prints a marker such as [x]."""
    if v == "" or re.fullmatch(r"\[\w+\]", v): return ""
    return f"{round(float(v), 1):g}" if float(v) < 1000 else str(round(float(v)))

def table(book, name, title):
    """(heading, rows) of a sheet. The heading row is the one after the last single-cell line."""
    rows = [r for r in book[name] if any(r)]; assert title in rows[0][0], (name, "is now", rows[0][0])
    i = next(i for i, r in enumerate(rows) if sum(map(bool, r)) > 3); head = [re.sub(r"\s*\[note \d+\]", "", c) for c in rows[i]]
    return head, [r + [""] * (len(head) - len(r)) for r in rows[i + 1:]]

def write(name, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(name, len(rows))

if "--offline" not in sys.argv: fetch()
book = sheets(RAW)
SEX = {"Persons": "All", "Males": "Men", "Females": "Women"}; MARK = {"[u]": "true"}
nations, seen = [], {}
for i, area in enumerate(["United Kingdom", "England", "Wales", "Scotland", "Northern Ireland"], 1):
    head, rows = table(book, f"Table_{i}", f"by sex, {area}"); assert head[1] == "Area of usual residence" and head[3:15] == [f"{s} {m}" for s in SEX for m in ("Number of deaths", "Rate per 100,000", "LCL", "UCL")], head
    for r in sorted(rows, key=lambda r: int(r[2])):
        assert r[1] == area and int(r[3]) == int(r[7]) + int(r[11]), r; seen[area, int(r[2])] = int(r[3])
        for j, s in enumerate(SEX.values()): nations.append(dict(zip(("area", "year", "sex", "deaths", "rate_per_100000", "rate_low", "rate_high"), (area, int(r[2]), s, r[3 + 4 * j], *(num(x) for x in r[4 + 4 * j:7 + 4 * j])))))
years = sorted({y for a, y in seen}); assert years == list(range(2001, years[-1] + 1)) and years[-1] >= 2024
gap = {y: seen["United Kingdom", y] - sum(seen[a, y] for a in ("England", "Wales", "Scotland", "Northern Ireland")) for y in years}; print("UK less the four nations:", gap); assert all(abs(g) < 60 for g in gap.values()), gap
write("nations.csv", nations)
head, rows = table(book, "Table_6", "regions of England"); assert head == ["Year of death registration", "Sex", "Area code", "Area of usual residence", "Number of deaths", "Rate per 100,000", "LCL", "UCL"], head
write("regions.csv", [dict(zip(("region", "year", "sex", "deaths", "rate_per_100000", "rate_low", "rate_high"), (r[3], int(r[0]), SEX[r[1]], r[4], num(r[5]), num(r[6]), num(r[7])))) for r in sorted(rows, key=lambda r: (r[3], int(r[0]), list(SEX).index(r[1])))])
head, rows = table(book, "Table_7", "five-year age group, United Kingdom"); ages = []
for r in rows:
    for j in range(4, len(head), 5):
        a = head[j].split(" ")[0]; assert head[j:j + 3] == [f"{a} Number of deaths", f"{a} Rate per 100,000", f"{a} Marker"], head[j:j + 5]
        ages.append({"year": int(r[2]), "sex": SEX[r[3]], "age": {"<1": "Under 1", "01-04": "1-4", "05-09": "5-9", "90+": "90 and over"}.get(a, a), "deaths": r[j], "rate_per_100000": num(r[j + 1]), "low_reliability": MARK.get(r[j + 2], "false")})
off = {y: d for y in years if (d := sum(int(a["deaths"]) for a in ages if a["year"] == y and a["sex"] == "All") - seen["United Kingdom", y])}; print("ages less total:", off); assert all(abs(d) <= 2 for d in off.values()), off
write("ages.csv", sorted(ages, key=lambda a: a["year"]))
head, rows = table(book, "Table_11", "deprivation quintile, England"); assert head[3] == "Males Rate per 100,000" and head[7] == "Females Rate per 100,000", head
write("deprivation-england.csv", [{"year": int(r[0]), "sex": s, "deprivation_fifth": r[1], "deaths": r[j], "rate_per_100000": num(r[j + 1]), "rate_low": num(r[j + 2]), "rate_high": num(r[j + 3])} for r in sorted(rows, key=lambda r: (int(r[0]), r[1])) for s, j in (("Men", 2), ("Women", 6))])
