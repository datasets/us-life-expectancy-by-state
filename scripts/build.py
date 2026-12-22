"""Build data/*.csv from archive/state-<year>.csv and archive/us-<year>.csv (CDC/NCHS life tables).
    python3 scripts/build.py        (standard library only)

life-expectancy.csv: at birth and at 65, one row per year, state (or DC) and sex. us.csv: the same for the
whole country, which has newer years than the states. life-tables.csv: the full state tables, one row per
year, state, sex and age.
Years are rounded to 3 decimals; nothing is estimated here. Standard errors are blank where the source's are
missing (New Mexico men aged 100 and over, 2019) or plainly wrong (Indiana men and women, 2019). Stops if a year, state, sex or age is missing or
repeated, a table's title does not match its file, a table's own columns disagree, a value is impossible,
both sexes together do not fall between men and women, or the states do not bracket the national figure.
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2018
SEXES = {"1": "total", "2": "male", "3": "female"}
STATES = dict(x.split(":") for x in (
    "AL:Alabama|AK:Alaska|AZ:Arizona|AR:Arkansas|CA:California|CO:Colorado|CT:Connecticut|DE:Delaware|"
    "DC:District of Columbia|FL:Florida|GA:Georgia|HI:Hawaii|ID:Idaho|IL:Illinois|IN:Indiana|IA:Iowa|KS:Kansas|"
    "KY:Kentucky|LA:Louisiana|ME:Maine|MD:Maryland|MA:Massachusetts|MI:Michigan|MN:Minnesota|MS:Mississippi|"
    "MO:Missouri|MT:Montana|NE:Nebraska|NV:Nevada|NH:New Hampshire|NJ:New Jersey|NM:New Mexico|NY:New York|"
    "NC:North Carolina|ND:North Dakota|OH:Ohio|OK:Oklahoma|OR:Oregon|PA:Pennsylvania|RI:Rhode Island|"
    "SC:South Carolina|SD:South Dakota|TN:Tennessee|TX:Texas|UT:Utah|VT:Vermont|VA:Virginia|WA:Washington|"
    "WV:West Virginia|WI:Wisconsin|WY:Wyoming").split("|"))
# The 2019 Indiana file gives men and women the standard errors of a much larger population. The printed report
# (NVSR 70-18, tables A and B) has the right ones at birth and at 65: used here; the other ages are left blank.
PRINTED_SE = {(2019, "IN", "male"): ("0.081", "0.041"), (2019, "IN", "female"): ("0.075", "0.041")}
OUT = ["qx", "lx", "dx", "Lx", "Tx", "ex"]


def stop(msg):
    raise SystemExit(f"build: {msg}")


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read(path, header):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != header:
            stop(f"{path.name}: columns changed: {reader.fieldnames}")
        return list(reader)


def check(where, table):
    """A table must have ages 0-100 and agree with itself."""
    if sorted(table) != list(range(101)):
        stop(f"{where}: ages missing")
    for age, r in table.items():
        q, l, d, _, t, e = (float(r[c]) for c in OUT)
        if not 0 <= q <= 1 or l <= 0 or abs(q * l - d) > 0.5 or abs(t / l - e) > 0.02:
            stop(f"{where}, age {age}: columns disagree: {r}")
        if age < 100 and abs(l - d - float(table[age + 1]["lx"])) > 0.5:
            stop(f"{where}, age {age}: survivors do not add up")
    if not 60 < float(table[0]["ex"]) < 95 or not 10 < float(table[65]["ex"]) < 30:
        stop(f"{where}: life expectancy out of range")


def years(kind):
    found = sorted(int(m[1]) for p in (ROOT / "archive").glob(f"{kind}-*.csv") if (m := re.fullmatch(kind + r"-(\d{4})\.csv", p.name)))
    if not found or found != list(range(FIRST, found[-1] + 1)):
        stop(f"{kind}: years missing: {found}")
    return found


def between(where, get):
    if not get("male") <= get("total") <= get("female"):
        stop(f"{where}: both sexes together is not between men and women")


state, us = {}, {}
for y in years("state"):
    for r in read(ROOT / "archive" / f"state-{y}.csv",
                  ["file_area", "table", "title_area", "title_population", "age"] + OUT + ["se_qx", "se_ex"]):
        code, kind = r["table"].split("-")
        name = r["file_area"].replace("-", " ")
        if STATES.get(code) != r["title_area"] or name not in (code, STATES[code]):
            stop(f"{y} {r['table']}: file {r['file_area']} is titled {r['title_area']}")
        if not re.search({"1": r"\btotal\b", "2": r"\bmales?\b", "3": r"\bfemales?\b"}[kind], r["title_population"]):
            stop(f"{y} {r['table']}: titled {r['title_population']}")
        if state.setdefault((y, code, SEXES[kind]), {}).setdefault(int(r["age"]), r) is not r:
            stop(f"{y} {r['table']} age {r['age']} repeated")
for y in years("us"):
    for r in read(ROOT / "archive" / f"us-{y}.csv", ["file", "sex", "age"] + OUT):
        if us.setdefault((y, r["sex"]), {}).setdefault(int(r["age"]), r) is not r:
            stop(f"us {y} {r['sex']} age {r['age']} repeated")

last = max(k[0] for k in state)
if set(state) != {(y, c, s) for y in range(FIRST, last + 1) for c in STATES for s in SEXES.values()}:
    stop("a state, year or sex is missing")
if set(us) != {(y, s) for y in range(FIRST, max(k[0] for k in us) + 1) for s in SEXES.values()} or max(us)[0] < last:
    stop("a national year or sex is missing")
for k, t in list(state.items()) + list(us.items()):
    check(k, t)

ex = lambda t, age: float(t[age]["ex"])  # noqa: E731
for y in range(FIRST, last + 1):
    for age in (0, 65):
        for c in STATES:
            between((y, c, age), lambda s: ex(state[y, c, s], age))
        for s in SEXES.values():
            v = [ex(state[y, c, s], age) for c in STATES]
            if not min(v) < ex(us[y, s], age) < max(v):
                stop(f"{y} {s} at {age}: national figure is outside the range of the states")
for y, _ in us:
    between((y, "US"), lambda s: ex(us[y, s], 0))

# Men or women alone are about half the people, so their standard errors must be clearly larger than for both.
wrong = {k for k, t in state.items() if k[2] != "total"
         and float(t[0]["se_ex"]) < 1.15 * float(state[k[0], k[1], "total"][0]["se_ex"])}
if wrong - set(PRINTED_SE):
    stop(f"standard errors look wrong: {wrong - set(PRINTED_SE)}")
for k in wrong:
    for age, r in state[k].items():
        r["se_qx"], r["se_ex"] = "", {0: PRINTED_SE[k][0], 65: PRINTED_SE[k][1]}.get(age, "")

order = list(STATES)
f3 = lambda x: x and f"{float(x):.3f}"  # noqa: E731
write("life-expectancy.csv",
      ["year", "state_code", "state", "area_type", "sex", "life_expectancy_at_birth", "se_at_birth",
       "life_expectancy_at_65", "se_at_65"],
      [[y, c, STATES[c], "district" if c == "DC" else "state", s, f3(state[y, c, s][0]["ex"]), f3(state[y, c, s][0]["se_ex"]),
        f3(state[y, c, s][65]["ex"]), f3(state[y, c, s][65]["se_ex"])]
       for y in range(FIRST, last + 1) for c in order for s in SEXES.values()])
write("us.csv", ["year", "sex", "life_expectancy_at_birth", "life_expectancy_at_65"],
      [[y, s, f3(t[0]["ex"]), f3(t[65]["ex"])] for (y, s), t in sorted(us.items(), key=lambda k: (k[0][0], list(SEXES.values()).index(k[0][1])))])

write("life-tables.csv", ["year", "state_code", "sex", "age", "probability_of_dying", "survivors", "deaths", "person_years",
                          "person_years_above", "life_expectancy", "se_probability_of_dying", "se_life_expectancy"],
      [[y, c, s, age, f"{float(r['qx']):.6f}", f"{float(r['lx']):.1f}", f"{float(r['dx']):.1f}", f"{float(r['Lx']):.1f}",
        f"{float(r['Tx']):.0f}", f3(r["ex"]), r["se_qx"] and f"{float(r['se_qx']):.6f}", f3(r["se_ex"])]
       for y in range(FIRST, last + 1) for c in order for s in SEXES.values() for age, r in sorted(state[y, c, s].items())])
print(f"states {FIRST}-{last}, national to {max(us)[0]}; {len(state)} state tables")
