"""Download the CDC's state and national life tables from its public file server.
    python3 scripts/fetch.py        (standard library only; about 5 minutes the first time, seconds after)

The National Center for Health Statistics puts each year's tables in one folder on ftp.cdc.gov: four small
Excel files per state and year (both sexes, male, female, standard errors). State tables up to 2022, and all
national ones, are filed under the report they belong to (National Vital Statistics Reports, "NVSR"). State
tables from 2023 have a folder of their own under nvss/life-expectancy. This script looks through both places,
finds the folders that hold state or national life tables, and reads the files. A folder already in archive/ is only downloaded again if a file in it has changed.

Writes archive/state-<year>.csv and archive/us-<year>.csv, every figure exactly as in the Excel files, and
archive/sources.json (URL, date on the server, bytes and sha256 of every file). The Excel files, about 30 MB
in all, are not kept.
"""
import concurrent.futures, csv, datetime, hashlib, html, io, json, pathlib, re, time, urllib.request, zipfile
import xml.etree.ElementTree as ET

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BASE = "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/"
REPORTS, OWN = BASE + "Publications/NVSR/", BASE + "nvss/life-expectancy/"
FIRST_VOLUME = 69  # NVSR volume 69 (2020) has the 2018 tables
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SEX = {"1": "total", "2": "male", "3": "female"}
TYPOS = {"Illinois, 20120": "Illinois, 2020"}  # in the title of 71-02/IL4.xlsx
OUT = ["qx", "lx", "dx", "Lx", "Tx", "ex"]


def stop(msg):
    raise SystemExit(f"fetch: {msg}")


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            if url.endswith("/") and b"</html>" not in body.lower():
                raise ValueError("folder listing cut off")
            return body
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                stop(f"{url}: {e}")
            time.sleep(5 * attempt)


def listing(url):
    """[(name, 'date time size')] for a folder on the server."""
    page = html.unescape(re.sub(r"<[^>]*>", " ", re.sub(r"(?i)<br\s*/?>", "\n", get(url).decode("utf-8", "replace"))))
    found = re.findall(r"^\s*(\d+/\d+/\d+)\s+(\d+:\d+ [AP]M)\s+(<dir>|\d+)\s+(\S+)\s*$", page, re.M)
    if not found:
        stop(f"{url}: folder listing not recognised")
    return [(name, f"{day} {clock} {size}") for day, clock, size, name in found]


def cells(body):
    """The first sheet as a list of {column letter: text}."""
    z = zipfile.ZipFile(io.BytesIO(body))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        shared = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        row = {}
        for c in r.iter(NS + "c"):
            v = c.find(NS + "v")
            if v is not None:
                text = shared[int(v.text)] if c.get("t") == "s" else v.text
                row[re.match("[A-Z]+", c.get("r")).group()] = re.sub(r"\s+", " ", text.replace("\u2013", "-")).strip()
        rows.append(row)
    return rows


def ages(url, rows):
    """The 101 age rows, checked to run 0-1, 1-2 ... 100 and over."""
    out = [r for r in rows if re.match(r"\d", r.get("A", ""))]
    starts = [int(re.match(r"\d+", r["A"]).group()) for r in out]
    if starts != list(range(101)):
        stop(f"{url}: ages are not 0 to 100: {starts}")
    return out


def parse(url, body, kind):
    """(title, [[values] for ages 0-100])"""
    rows = cells(body)
    title = rows[0].get("A", "")
    for wrong, right in TYPOS.items():
        title = title.replace(wrong, right)
    heads = [r for r in rows[1:6] if not re.match(r"\d", r.get("A", ""))]
    if kind == "4":
        if not any([r.get(c) for c in "BCDEFG"] == ["Both sexes", "Male", "Female"] * 2 for r in heads) or \
                not any(re.match("Standard errors of (the )?probability of dying", r.get("B") or r.get("C") or "") for r in heads):
            stop(f"{url}: standard error columns changed: {heads}")
    elif not any([re.sub(r"[^A-Za-z]", "", r.get(c, "")) for c in "BCDEFG"] == OUT for r in heads):  # the wording above varies
        stop(f"{url}: columns changed: {heads}")
    values = [[r.get(c, "") for c in "BCDEFG"] for r in ages(url, rows)]
    for v in values:
        if [i for i, x in enumerate(v) if not re.fullmatch(r"[\d.]+(E-?\d+)?", x) and (x or kind != "4")]:
            stop(f"{url}: not a number in {v}")  # one standard error is blank in the source (NM men, 100+, 2019)
    return title, values


def state_kind(name):
    m = re.fullmatch(r"(?:([A-Z]{2})([1-4])|([A-Za-z-]+)-([1-4])-(?:Total|Male|Female|SE))\.xlsx", name)
    return m and (m[1] or m[3], m[2] or m[4])


def download(base, names):
    def one(name):
        url = base + name
        body = get(url)
        time.sleep(0.2)
        return name, url, body
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        return list(pool.map(one, names))


def record(files, name, stamp, body):
    files.append({"file": name, "server": stamp, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})


def main():
    ARCHIVE.mkdir(exist_ok=True)
    path = ARCHIVE / "sources.json"
    old = {f["url"]: f for f in json.loads(path.read_text())["folders"]} if path.exists() else {}
    today, folders = datetime.date.today().isoformat(), []
    reports = [f for f, _ in listing(REPORTS) if (m := re.fullmatch(r"(\d+)[-_]\d+", f)) and int(m[1]) >= FIRST_VOLUME]
    own = [f for f, s in listing(OWN) if s.endswith("<dir>")]
    if not own:
        stop(f"{OWN}: no folders")
    for base, folder in [(REPORTS, f) for f in reports] + [(OWN, f) for f in own]:
        url_folder = base + folder + "/"
        items = dict(listing(url_folder))
        states = {n: s for n, s in items.items() if state_kind(n)}
        national = {n: s for n, s in items.items() if re.fullmatch(r"(?i)table0[1-3]\.xlsx", n)}
        wanted = states or national
        if not wanted or (states and len(states) != 204):
            if states:
                stop(f"{folder}: {len(states)} state files, expected 204")
            continue
        before = old.get(url_folder)
        if before and {f["file"]: f["server"] for f in before["files"]} == wanted and \
                (not before["output"] or (ARCHIVE / before["output"]).exists()):
            folders.append(before)
            continue
        files, rows, years = [], [], set()
        for name, url, body in download(url_folder, sorted(wanted)):
            record(files, name, wanted[name], body)
            if states:
                kind = state_kind(name)[1]
                title, values = parse(url, body, kind)
                t = re.fullmatch(r"Table ([A-Z]{2})\W+(\d)\. (.+): (.+), (\d{4})", title)
                if not t or t[2] != kind:
                    stop(f"{url}: title not recognised: {title!r}")
                years.add(t[5])
                rows.append((t[1], kind, state_kind(name)[0], t[3], t[4], values))
            else:
                title = cells(body)[0].get("A", "")
                t = re.fullmatch(r"Table \w+\. (?:Complete )?(?:L|l)ife table for (?:the )?(total population|males|females): "
                                 r"United States, (\d{4})", title)
                if not t:
                    rows = None  # a report on something else
                    print(f"{folder}: not a national life table: {title!r}", flush=True)
                    break
                years.add(t[2])
                rows.append((name, {"total population": "total", "males": "male", "females": "female"}[t[1]],
                             parse(url, body, "1")[1]))
        if rows is None:
            continue
        if len(years) != 1:
            stop(f"{folder}: tables for more than one year: {years}")
        year = years.pop()
        output = f"{'state' if states else 'us'}-{year}.csv"
        if any(f["output"] == output for f in folders):
            stop(f"{folder}: a second set of tables for {output}")
        with open(ARCHIVE / output, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            if states:
                errors = {r[0]: r for r in rows if r[1] == "4"}
                w.writerow(["file_area", "table", "title_area", "title_population", "age"] + OUT + ["se_qx", "se_ex"])
                for code, kind, file_area, population, area, values in rows:
                    if kind == "4":
                        continue
                    if errors[code][4] != area or errors[code][2] != file_area:
                        stop(f"{folder}: {code}: standard errors are for {errors[code][4]}, not {area}")
                    k = int(kind) - 1
                    for age, v in enumerate(values):
                        se = errors[code][5][age]
                        w.writerow([file_area, f"{code}-{kind}", area, population, age] + v + [se[k], se[k + 3]])
            else:
                w.writerow(["file", "sex", "age"] + OUT)
                for name, sex, values in rows:
                    for age, v in enumerate(values):
                        w.writerow([name, sex, age] + v)
        folders.append({"folder": folder, "url": url_folder, "output": output, "retrieved": today, "files": files})
        print(f"{folder}: {output}, {len(files)} files", flush=True)
    text = json.dumps({"userAgent": UA, "folders": folders}, indent=1)
    path.write_text(re.sub(r"\{\s+(\"file\"[^}]*?)\s+\}", lambda m: "{" + re.sub(r"\s*\n\s*", " ", m[1]) + "}", text) + "\n")
    print(f"{len(folders)} folders: " + ", ".join(f["output"] for f in folders))


main()
