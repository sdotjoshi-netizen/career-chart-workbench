#!/usr/bin/env python3
"""
Career-Chart Workbench v1
=========================
Birth details -> sidereal chart -> engine facts -> the user's plain-words rules -> labelled professions.

It predicts as the rules say. It does NOT test rules against chance or any statistic, and a prediction never reads a
known profession. The labels come from the four frozen lists (FOUR_LISTS_v1.md); the engine is the frozen
06_ENGINE_v7.py (its old profession selection, sets A to E, is not used).

Commands (run from this folder):
  python3 workbench.py chart   --label "Chart 1: Lucknow, India" --date 1981-12-11 --time 09:33 --offset +05:30 --lat "26 N 50" --lon "80 E 56"
  python3 workbench.py chart   ... --rules R1,R2        (default: the standard rules, marked in rules.json)   [--edu17 Y|N] [--label "Chart 1: Place"] [--tzname IST]
  python3 workbench.py compile --charts MY_CHARTS.csv [--rules all] [--out compiled.csv]
  python3 workbench.py rules                              (list and validate the stored rules)
  python3 workbench.py menu                               (what the user can do)
  python3 workbench.py labels                             (the profession name index: direct and supporting items)
Needs: python3 and pyswisseph (pip install pyswisseph).
"""
import argparse, collections, csv, importlib.util, json, os, re, sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_PATH = os.path.join(HERE, "06_ENGINE_v7.py")
LISTS_PATH = os.path.join(HERE, "FOUR_LISTS_v1.md")
RULES_PATH = os.path.join(HERE, "rules.json")
LABEL_VERSION = "Four frozen lists v1 (Core Professions v1 + 4th list v3)"
ENGINE_VERSION = "06_ENGINE_v7 (frozen)"

# ------------------------------------------------------------------ engine and ephemeris
def load_engine():
    spec = importlib.util.spec_from_file_location("engine7", ENGINE_PATH)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
E = load_engine()

try:
    import swisseph as swe
    swe.set_sid_mode(swe.SIDM_LAHIRI)
except ImportError:
    swe = None

# ------------------------------------------------------------------ labels (the four frozen lists)
PLANET_NAMES = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]

def load_labels(path=LISTS_PATH):
    t = open(path, encoding="utf-8").read()
    s1 = t.split("# LIST 1")[1].split("# LIST 2")[0]; s2 = t.split("# LIST 2")[1].split("# LIST 3")[0]
    s3 = t.split("# LIST 3")[1].split("# LIST 4")[0]; s4 = t.split("# LIST 4")[1]
    def rows(s):
        out = []
        for l in s.splitlines():
            if l.startswith("|") and not l.startswith("|---") and not re.match(r"\|\s*(House|Planet|Group)\s*\|", l):
                out.append([c.strip() for c in l.strip().strip("|").split("|")])
        return out
    def tok(x):
        x = x.strip(); m = re.fullmatch(r"H(\d+)", x)
        return ("H", int(m.group(1))) if m else ("P", x)
    def toks(cell):
        out = []
        for part in cell.split(";"):
            p = re.sub(r"\([^)]*\)", "", part).strip()
            if not p: continue
            if p.startswith("COMBO"):
                a, b = [x.strip() for x in p[5:].split("+")]; out.append(("combo", tok(a), tok(b)))
            else: out.append(tok(p))
        return out
    L1 = {int(r[0]): r[2] for r in rows(s1)}
    L2 = {int(r[0]): re.findall(r"(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn) \(([^)]*)\)", r[1]) for r in rows(s2)}
    L3 = {r[0]: r[1] for r in rows(s3)}
    L4 = []
    for r in rows(s4):
        if len(r) < 4: continue
        name = re.sub(r"\s*\[PROVISIONAL[^\]]*\]", "", r[1])
        short = "Sports person (combat)" if "combat" in name else name.split(" (")[0].split(",")[0]
        L4.append(dict(group=r[0], profession=name, short=short, provisional="PROVISIONAL" in r[1],
                       direct=toks(r[2]), supp=toks(r[3])))
    return dict(L1=L1, L2=L2, L3=L3, L4=L4)

LAB = load_labels()

# ------------------------------------------------------------------ the name index (rebuilt 26 Nov)
# List 4 now holds ONLY combos (the rows the frozen file marks COMBO). Every other profession name is matched
# from the wording of Lists 1 and 3 (single houses and single planets), found by the keywords below.
# Direct = a house or planet whose List 1 / List 3 wording names the profession.
# Supporter = wording that names a neighbouring work (second pattern), plus a List 2 karaka planet whose
# signification (the words in brackets in List 2) names the profession's work. Supporters are never counted as direct.
# Professions with no core wording (retired) and subtypes of named professions (Bucket B) are not in the index.
NAME_RULES = {   # short name: (direct pattern, supporter pattern); matched against lower-case wording
    "Sports person": (r"athletic|sports", r"prowess"),
    "Singer": (r"singer|vocalist", r"music"),
    "Musician": (r"music", r""),
    "Dancer": (r"danc", r""),
    "Actor": (r"\bacting|\bactors?\b", r"entertainment"),
    "Author": (r"\bauthors?\b|\bwriting", r"journalis|publish"),
    "Businessman": (r"merchant|commerce|business|retail", r"trade|sales"),
    "Entrepreneur": (r"entrepreneur", r"personal enterprise|business|enterprise"),
    "Executive": (r"executive|leaders of large organi|commercial leaders", r"executive leadership|administrative"),
    "Politician": (r"politic|minister|public office|legislat|mantri", r"government"),
    "Lawyer": (r"\blegal|litigat|lawyer|judges", r"law enforcement"),
    "Clergy": (r"priest|religious preceptor|spiritual teacher|guru|spiritual preceptor|officiating|monastic", r"religio|ashram|monaster|spiritual"),
    "University professor": (r"professor", r"teacher|education|lecturing"),
    "Scientist": (r"(?<!occult )scientists", r"research|modern science"),
    "Mathematician": (r"mathematic", r"statistic|coding"),
    "Engineer": (r"engineering", r""),
    "Aerospace or aeronautical engineer": (r"aerospace|aviation", r"engineering"),
    "Chef": (r"cooking|culinary|food and beverage", r"catering|dining|food"),
    "Military officer": (r"military|army|navy|naval", r"police|security|law enforcement"),
    "Physician": (r"physician", r"healing|medical|surgical|disease|illness|health"),
    "Surgeon": (r"surgeon|surgical", r"medical"),
    "Pharmacologist": (r"pharmacolog|pharmaceutical", r"druggist|toxicolog|chemical"),
    "Astrologer": (r"astrolog", r""),
}

# Display names (the name shown in the output) where the user asked for a different name than the frozen list.
DISPLAY_NAME = {"Clergy": "Spiritual person", "Lawyer": "Legal Professions",
                "University professor": "Higher Education and Academia", "Actor": "Performing Arts",
                "Aerospace or aeronautical engineer": "Aerospace and Aviation"}

# Changes to the direct / supporter items of existing names (ruling of 26 Nov, from the List 1 and List 3 coverage check).
EXTRA_DIRECT = {"Businessman": ["H3", "H11"], "Chef": ["Moon"], "Scientist": ["H8", "Rahu"],
                "Pharmacologist": ["Sun", "Ketu"], "Physician": ["H12"], "Clergy": ["H12"]}
DROP_SUPP = {"Executive": ["H6"]}

# New names (26 Nov) for List 1 and List 3 traits that no existing name covers. Each lists the houses and planets whose
# List 1 / List 3 wording names the work (direct), and the few List 2 karaka supporters. Names are placed in the index, not in the frozen list.
NEW_NAMES = {   # name: (direct, supporters)
    "Model": ("H1", ""), "Public speaker or lecturer": ("H2; Mercury", ""),
    "Banker or financial professional": ("H2; H5; H6; Mercury; Jupiter", ""),
    "Accountant or tax auditor": ("H8; Mercury", ""),
    "Journalist or media professional": ("H3; H9; Mercury; Rahu", ""),
    "Translator or interpreter": ("H3; Mercury; Rahu", ""),
    "Craftsperson or artisan": ("H3; Mercury; Saturn", ""),
    "Transport or automobile professional": ("H3; H4", "Venus"),
    "Real estate, property or construction professional": ("H4; Mars", ""),
    "Architect or interior designer": ("H4; Venus", ""),
    "Farmer or livestock keeper": ("H4; Moon; Venus; Saturn", ""),
    "Hospitality manager": ("H4; Moon; Venus", ""),
    "Marine, shipping or water-utility professional": ("H4; Moon", ""),
    "Teacher": ("H2; H5; Jupiter", "Mercury"),
    "Artist, painter or photographer": ("H5; Venus", ""),
    "Nurse or rehabilitation practitioner": ("H6; Moon", ""),
    "Police or security officer": ("H6; Mars", ""), "Emergency responder": ("Mars", ""),
    "Clerk or administrative employee": ("H6; Mercury", ""),
    "Labourer or service worker": ("H6; Saturn", ""),
    "Public relations professional": ("H7; Moon", ""),
    "Diplomat": ("H7; H9; H12; Rahu", ""),
    "Investigator": ("H8; Ketu", ""), "Occult practitioner": ("H8; Rahu", ""),
    "Comedian or stage magician": ("Mercury", ""),
    "Funeral or mortuary professional": ("H8; Saturn", ""),
    "Insurance or estate-planning professional": ("H8", ""),
    "Philosopher": ("H9; Jupiter", ""),
    "Non-profit, charity or mission leader": ("H9; H11; H12; Jupiter", ""),
    "Government official": ("H10; Sun", ""),
    "Import/export trader": ("H12; Rahu", ""), "Immigration specialist": ("H12; Rahu", ""),
    "Worker in secluded institutions": ("H12", ""),
    "Commodity or materials trader": ("Sun; Venus", ""),
    "Fashion, garment or beauty professional": ("Moon; Venus; Ketu", ""),
    "Wedding planner or relationship counselor": ("Venus", ""),
    "Mining, oil or geology professional": ("Saturn", ""),
    "Mason, stone worker or sculptor": ("Saturn", ""),
    "Conservator or antique dealer": ("Saturn", ""),
    "Postal or telecom worker": ("Mercury", ""), "Software or coding professional": ("Ketu", ""),
    "Chemical or intoxicant trader": ("Rahu", ""),
}

def _tok_list(txt):
    out = []
    for x in txt.split(";"):
        x = x.strip()
        if not x: continue
        m = re.fullmatch(r"H(\d+)", x); out.append(("H", int(m.group(1))) if m else ("P", x))
    return out

def _wording_tokens(pattern):
    """All single tokens (H n / planet) whose List 1 or List 3 wording matches the pattern."""
    if not pattern: return []
    out = []
    for h, txt in LAB["L1"].items():
        txt = re.sub(r"when influenced by mars:.*", "", txt.lower())     # a conditional clause is not a single signification
        if re.search(pattern, txt): out.append(("H", h))
    for p, txt in LAB["L3"].items():
        if re.search(pattern, txt.lower()): out.append(("P", p))
    return out

def build_name_index():
    old = {r["short"]: r for r in LAB["L4"]}
    rows = []
    for r in LAB["L4"]:
        if any(it[0] == "combo" for it in r["direct"]):                   # combo rows stay as the frozen list has them
            rows.append(dict(r, direct=[it for it in r["direct"] if it[0] == "combo"], supp=[it for it in r["supp"] if it[0] == "combo"]))
        elif r["short"] in NAME_RULES:
            dpat, spat = NAME_RULES[r["short"]]
            direct = _wording_tokens(dpat)
            # List 2 karaka rule (26 Nov): a planet that is karaka of a house supports only the traits its List 2
            # signification names (e.g. Mars, karaka of house 3: courage, enterprise, prowess), never the house's other work.
            both = "|".join(x for x in (dpat, spat) if x)
            karaka = [("P", p) for h, lst in LAB["L2"].items() for p, sig in lst if re.search(both, sig.lower())]
            supp = [t for t in dict.fromkeys(_wording_tokens(spat) + karaka) if t not in direct]
            for t in _tok_list(";".join(EXTRA_DIRECT.get(r["short"], []))):
                if t not in direct: direct.append(t)
            drop = _tok_list(";".join(DROP_SUPP.get(r["short"], [])))
            supp = [t for t in supp if t not in drop and t not in direct]
            rows.append(dict(r, direct=direct, supp=supp, short=DISPLAY_NAME.get(r["short"], r["short"])))
    for name, (d, sp) in NEW_NAMES.items():
        rows.append(dict(group="Added 26 Nov", profession=name, short=name, provisional=False,
                         direct=_tok_list(d), supp=_tok_list(sp)))
    return rows

LAB["L4_FILE"] = LAB["L4"]            # the frozen list, as written
LAB["L4"] = build_name_index()

def tok_text(it):
    return f"{it[1][1]} + {it[2][1]}".replace("('", "") if it[0] == "combo" else (f"H{it[1]}" if it[0] == "H" else it[1])

def _name_tok(it):
    f = lambda x: f"H{x[1]}" if x[0] == "H" else x[1]
    return f"{f(it[1])} + {f(it[2])}" if it[0] == "combo" else f(it)

def name_index_text():
    lines = ["| Name | Direct (from Lists 1 and 3 wording, or the combo) | Supporters |", "|---|---|---|"]
    for r in LAB["L4"]:
        lines.append(f"| {r['short']} | {'; '.join(_name_tok(i) for i in r['direct']) or 'none'} | {'; '.join(_name_tok(i) for i in r['supp']) or 'none'} |")
    lines += ["", "A pair joined by + is a combo: both items must be present in the chart's triggers. Items separated by ; are single items, any one of which is enough.",
              "", "## By planet and house (names each single item reaches directly)", "", "| Item | Names it reaches directly |", "|---|---|"]
    reach = collections.defaultdict(list)
    for r in LAB["L4"]:
        for it in r["direct"]:
            if it[0] != "combo": reach[it].append(r["short"])
    for it in [("P", p) for p in PLANET_NAMES] + [("H", h) for h in range(1, 13)]:
        lines.append(f"| {_name_tok(it)} | {'; '.join(sorted(reach[it])) or 'none'} |")
    return "\n".join(lines)

def match(items, tokens):
    for it in items:
        if it[0] == "combo":
            if it[1] in tokens and it[2] in tokens: return True
        elif it in tokens: return True
    return False

def direct_hits(row, tokens):
    return sum((it[1] in tokens and it[2] in tokens) if it[0] == "combo" else (it in tokens) for it in row["direct"])

# ------------------------------------------------------------------ chart from birth details
SIGN_PLANETS = dict(Sun=0, Moon=1, Mars=2, Mercury=3, Jupiter=4, Venus=5, Saturn=6)

def parse_offset(s):
    s = str(s).strip(); sg = -1 if s.startswith("-") else 1
    parts = s.lstrip("+-").split(":"); return sg * (int(parts[0]) + (int(parts[1]) / 60 if len(parts) > 1 else 0))

def parse_coord(v, kind):
    """Accepts 26.83, '26 N 50', '80 E 56', '112 W 04', '33 N 26 30'. kind 'lat' or 'lon'."""
    s = str(v).strip()
    try: return float(s)
    except ValueError: pass
    m = re.fullmatch(r"(\d+)\s*([NSEWnsew])\s*(\d+)?\s*(\d+)?", s)
    if not m: raise ValueError(f"cannot read coordinate {v!r}")
    val = int(m.group(1)) + int(m.group(3) or 0) / 60 + int(m.group(4) or 0) / 3600
    return -val if m.group(2).upper() in "SW" else val

def parse_place_old(place):
    """Dataset style: 'Oslo, Norway (10 E 45, 59 N 55)'."""
    m = re.search(r"\((\d+) ([EW]) (\d+)(?: (\d+))?, (\d+) ([NS]) (\d+)(?: (\d+))?\)", place or "")
    if not m: return None
    g = m.groups()
    lo = (int(g[0]) + int(g[2]) / 60 + int(g[3] or 0) / 3600) * (1 if g[1] == "E" else -1)
    la = (int(g[4]) + int(g[6]) / 60 + int(g[7] or 0) / 3600) * (1 if g[5] == "N" else -1)
    return la, lo

def compute(date, time, offset, lat, lon):
    if swe is None: sys.exit("pyswisseph is not installed. Run: pip install pyswisseph")
    fmt = "%Y-%m-%d %H:%M:%S" if str(time).count(":") == 2 else "%Y-%m-%d %H:%M"
    bd = datetime.strptime(f"{date} {time}", fmt); ut = bd - timedelta(hours=parse_offset(offset))
    jd = swe.julday(ut.year, ut.month, ut.day, ut.hour + ut.minute / 60 + ut.second / 3600)
    ids = dict(Sun=swe.SUN, Moon=swe.MOON, Mars=swe.MARS, Mercury=swe.MERCURY, Jupiter=swe.JUPITER, Venus=swe.VENUS, Saturn=swe.SATURN)
    L, retro = {}, {}
    for k, v in ids.items():
        x, _ = swe.calc_ut(jd, v, swe.FLG_SIDEREAL | swe.FLG_SPEED); L[k] = x[0]
        if k in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn"): retro[k] = "Y" if x[3] < 0 else "N"
    x, _ = swe.calc_ut(jd, swe.MEAN_NODE, swe.FLG_SIDEREAL); L["Rahu"] = x[0]; L["Ketu"] = (x[0] + 180) % 360
    cusps, asc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL); L["Ascendant"] = asc[0]
    dec = {k: swe.calc_ut(jd, ids[k], swe.FLG_EQUATORIAL)[0][1] for k in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")}
    pos = {k: (int(L[k] // 30) + 1, L[k] % 30) for k in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ascendant"]}
    return dict(birth=bd, pos=pos, retro=retro), L, dec

def build_chart(date, time, offset, lat, lon):
    inp, L, dec = compute(date, time, offset, lat, lon)
    c = E.build(inp, dec); return c, inp, L, dec

# ------------------------------------------------------------------ rule types (the vocabulary the AI converts plain words into)
def _planets(spec, default=None):
    ps = spec.get("planets") or (default or E.PL)
    bad = [p for p in ps if p not in E.PL]
    if bad: raise ValueError(f"unknown planet(s): {bad}")
    return ps

def rt_planet_in_houses(c, spec):
    out = []; hs = spec["houses"]; frm = spec.get("from", "lagna")
    for p in _planets(spec):
        if spec.get("only_strong") and not (p in E.REAL and E.strong(c, p)): continue
        h = c.house[p]; hh = h if frm == "lagna" else (h - c.house["Moon"]) % 12 + 1
        if hh in hs:
            note = "" if frm == "lagna" else f" ({hh} from the Moon)"
            out.append((f"{p} in house {h}{note}", {("P", p), ("H", h)} if spec.get("house_labels", True) else {("P", p)}))
    return out

def rt_parivartana(c, spec):
    out = []
    for i, a in enumerate(E.REAL):
        for b in E.REAL[i + 1:]:
            if E.parivartana_pair(c, a, b):
                out.append((f"{a}-{b} parivartana (houses {c.house[a]},{c.house[b]})", {("P", a), ("P", b), ("H", c.house[a]), ("H", c.house[b])}))
    return out

def rt_own_or_exalted(c, spec):
    out = []
    for p in _planets(spec, E.REAL):
        if p not in E.REAL: continue
        if spec.get("only_strong") and not E.strong(c, p): continue
        s = c.sign[p]; what = "exalted" if s == E.EXALT[p] else ("own sign" if s in E.OWN[p] else None)
        if what and (spec.get("houses") is None or c.house[p] in spec["houses"]):
            out.append((f"{p} {what} ({E.SIGNS[s-1]}) in house {c.house[p]}", {("P", p), ("H", c.house[p])}))
    return out

def rt_influences_house(c, spec):
    out = []
    for h in spec["houses"]:
        for p in _planets(spec):
            if spec.get("only_strong") and not (p in E.REAL and E.strong(c, p)): continue
            if E.influences_house(c, p, h):
                how = "occupies" if c.house[p] == h else "aspects"
                out.append((f"{p} {how} house {h}", {("P", p), ("H", h)} if spec.get("house_labels", True) else {("P", p)}))
    return out

def rt_strongest_house(c, spec):
    hs, _ = E.house_strength(c, E.yogas(c)); top = max(hs.values())
    return [(f"House {h} is a strongest house (score {top:g})", {("H", h)}) for h in range(1, 13) if hs[h] == top]

def rt_karaka_in_own_house(c, spec):
    out = []
    for h, lst in LAB["L2"].items():
        for p, sig in lst:
            if c.house[p] == h: out.append((f"{p} (karaka of house {h}: {sig}) in house {h}", {("P", p), ("H", h)}))
    return out

def rt_yoga_present(c, spec):
    names = [n.lower() for n in spec.get("names", [])]; eff = spec.get("effective_only", True); out = []
    for y in E.yogas(c):
        if names and not any(n in y["name"].lower() for n in names): continue
        if eff and not y["effective"]: continue
        tk = {("P", p) for p in y["planets"]} | {("H", c.house[p]) for p in y["planets"]}
        out.append((f"{y['name']} yoga ({'+'.join(y['planets'])})", tk))
    return out

def rt_lord_in_house(c, spec):
    out = []; x = spec["lord_of"]; lord = c.lordh[x]
    if c.house[lord] in spec["in_houses"]:
        out.append((f"Lord of house {x} ({lord}) in house {c.house[lord]}", {("P", lord), ("H", c.house[lord])} if not spec.get("house_labels", True) else {("P", lord), ("H", x), ("H", c.house[lord])}))
    return out

RULE_TYPES = dict(planet_in_houses=rt_planet_in_houses, parivartana=rt_parivartana, own_or_exalted=rt_own_or_exalted,
                  influences_house=rt_influences_house, strongest_house=rt_strongest_house,
                  karaka_in_own_house=rt_karaka_in_own_house, yoga_present=rt_yoga_present, lord_in_house=rt_lord_in_house)
REQUIRED = dict(planet_in_houses=["houses"], influences_house=["houses"], lord_in_house=["lord_of", "in_houses"])

def load_rules():
    return json.load(open(RULES_PATH, encoding="utf-8"))["rules"]

def validate_rules(rules):
    problems = []; seen = set()
    for r in rules:
        for k in ("id", "name", "owner", "words", "spec"):
            if k not in r: problems.append(f"{r.get('id','?')}: missing {k}")
        if r.get("id") in seen: problems.append(f"{r.get('id')}: duplicate id")
        seen.add(r.get("id")); t = r.get("spec", {}).get("type")
        if t not in RULE_TYPES: problems.append(f"{r.get('id')}: unknown rule type {t!r}")
        else:
            for k in REQUIRED.get(t, []):
                if k not in r["spec"]: problems.append(f"{r['id']}: type {t} needs {k}")
    return problems

def select_rules(rules, which):
    if not which: return [r for r in rules if r.get("standard")] or rules
    if which.lower() == "all": return rules
    want = [x.strip() for x in which.split(",")]; chosen = [r for r in rules if r["id"] in want]
    missing = set(want) - {r["id"] for r in chosen}
    if missing: sys.exit(f"unknown rule id(s): {sorted(missing)}")
    return chosen

# ------------------------------------------------------------------ prediction
def predict(c, rule):
    trig = RULE_TYPES[rule["spec"]["type"]](c, rule["spec"])
    tokens = set().union(*[t for _, t in trig]) if trig else set()
    groups = collections.Counter(); supp = collections.Counter(); profs = []
    for row in LAB["L4"]:
        hit = direct_hits(row, tokens)
        if hit: groups[row["group"]] += hit; profs.append((row["short"], hit, len(row["direct"]), row["provisional"]))
        elif match(row["supp"], tokens): supp[row["group"]] += 1
    profs.sort(key=lambda x: (-x[1] / x[2], -x[1], x[0]))
    return dict(triggers=[d for d, _ in trig], groups=groups, profs=profs, supported=supp)

# ------------------------------------------------------------------ standard output (v1.1)
ITEM_REACH = collections.Counter()
for _r in LAB["L4"]:
    for _it in _r["direct"]: ITEM_REACH[_it] += 1
SPORTS = "Sports"
AXES = ["UES", "HES", "IND", "DEP", "HCD", "GOV", "SP", "ST", "PVT", "ODD", "BUS"]

def predict_std(tokens):
    """Names only. All Sports rows are clubbed into one entry 'Sports'; other professions stay separate.
    Ranking: sum of rarity weights (1/reach) of the matched direct items, then share of own items, then name.
    Group counts: distinct matched items in the group (a trigger counts once per group, not once per row)."""
    best, gitems, supp = {}, collections.defaultdict(set), collections.defaultdict(set)
    for row in LAB["L4"]:
        matched = [it for it in row["direct"] if ((it[1] in tokens and it[2] in tokens) if it[0] == "combo" else (it in tokens))]
        name = SPORTS if row["group"] == "Sports" else row["short"]
        if matched:
            sc = sum(1.0 / ITEM_REACH[it] for it in matched); fr = len(matched) / len(row["direct"])
            if name not in best or (sc, fr) > best[name][:2]: best[name] = (sc, fr, row["group"])
            gitems[row["group"]].update(matched)
        elif match(row["supp"], tokens): supp[row["group"]].add(name)
    ranked = sorted(best.items(), key=lambda kv: (-kv[1][0], -kv[1][1], kv[0]))
    sup_names = sorted(set().union(*supp.values()) - set(best)) if supp else []
    return dict(ranked=[(n, v[0]) for n, v in ranked], groups=collections.Counter({g: len(x) for g, x in gitems.items()}), supported=sup_names)

def ordinal(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(n % 10, 'th')}"

def sambandha_sets(c):
    out = []
    for i, a in enumerate(E.REAL):
        for b in E.REAL[i + 1:]:
            if not E.sambandha_pair(c, a, b): continue
            p, q = (a, b) if E.sambandha_causer(c, a) == b else (b, a)
            how = "sits with" if c.house[p] == c.house[q] else "aspects"
            if c.house[a] == c.house[b]: where = f"conjunction in house {c.house[a]}"
            else: where = f"houses {c.house[a]} and {c.house[b]}"
            out.append(dict(pair=f"{a} – {b}", desc=f"{p} is in {q}'s sign and {how} {q}; {where}",
                            tokens={("P", a), ("P", b), ("H", c.house[a]), ("H", c.house[b])}))
    return out

def parivartana_sets(c):
    out = []
    for desc, tk in rt_parivartana(c, {}):
        ps = [t[1] for t in tk if t[0] == "P"]; ps.sort(key=E.REAL.index); a, b = ps
        out.append(dict(pair=f"{a} – {b}", desc=f"{a} in {E.SIGNS[c.sign[a]-1]} and {b} in {E.SIGNS[c.sign[b]-1]}; houses {c.house[a]} and {c.house[b]}", tokens=tk))
    return out

def planet_note(c, x, p):
    if p in ("Rahu", "Ketu"): return ""
    fts, ftw = E.fts_list(c, p), E.ftw_list(c, p); parts = []
    dig = (x["dig"] or "").replace(", Own Sign", " and own sign").replace("Own Sign", "Own sign")
    if dig: parts.append(dig)
    if x["retro"] == "Y": parts.append("Retrograde")
    if "combust" in ftw: parts.append("Combust")
    if E.strong(c, p): parts.append("strong" + (" (directional strength)" if "dig" in fts else ""))
    elif ftw: parts.append("weak" + (" (close to the Sun)" if "moon<=45" in ftw else ""))
    t = ", ".join(parts); return t[:1].upper() + t[1:]

def dm(deg):
    m = int(round(deg * 60)); m = min(m, 1799); return f"{m // 60}°{m % 60:02d}′"

def ll(v, pos, neg):
    a = abs(v); d = int(a); m = int(round((a - d) * 60))
    if m == 60: d, m = d + 1, 0
    return f"{d}°{m:02d}′{pos if v >= 0 else neg}"

def clock12(t):
    parts = [int(x) for x in str(t).split(":")]; h, m = parts[0], parts[1]; sec = parts[2] if len(parts) > 2 else 0
    ap = "AM" if h < 12 else "PM"; h12 = h % 12 or 12
    return f"{h12}:{m:02d}" + (f":{sec:02d}" if sec else "") + f" {ap}"

def std_report(label, date, time, offset, lat, lon, rules, tzname=None, today=None, edu17=None):
    today = today or datetime.now()
    c, inp, L, dec = build_chart(date, time, offset, lat, lon); Y = E.yogas(c); hs, _ = E.house_strength(c, Y); f = E.run(inp)
    a = E.analyze(inp, dec, edu17); out = []
    dt = datetime.strptime(date, "%Y-%m-%d"); tz = tzname or f"UTC{offset}"
    out.append(f"**{label}, {dt.day} {dt.strftime('%b %Y')}, {clock12(time)} {tz} ({ll(lat,'N','S')}, {ll(lon,'E','W')})**")
    ld = L["Ascendant"] % 30; out.append(f"Lagna: **{E.SIGNS[c.asc-1]} {dm(ld)}**\n")
    out.append("| Planet | Position | House | Nakshatra | Notes |\n|---|---|---|---|---|")
    for x in f["t1"]:
        pl = x["pt"]
        if pl == "Ascendant": continue
        out.append(f"| {pl} | {E.SIGNS[c.sign[pl]-1]} {dm(L[pl] % 30)} | {x['house']} | {x['nak']}-{x['pada']} | {planet_note(c, x, pl)} |")
    cur = [d for d in f["dasha"] if d[1] <= today < d[2]]
    out.append(f"\n- **Dasha now:** " + (f"{cur[0][0]}, until {cur[0][2].day} {cur[0][2].strftime('%b %Y')}." if cur else "outside the 120-year table."))
    fmt = lambda ys: "; ".join(f"{n} ({'+'.join(p)})" for n, p in ys) or "none"
    out.append("- **Yogas formed and effective:** " + fmt([(y["name"], y["planets"]) for y in Y if y["effective"]]) + ".")
    out.append("- **Formed but not effective:** " + fmt([(y["name"], y["planets"]) for y in Y if not y["effective"]]) + ".")
    lv = sorted(set(hs.values()), reverse=True)[:3]; hl = lambda v: ", ".join(ordinal(h) for h in range(1, 13) if hs[h] == v)
    out.append("- **Strongest houses:** " + ", then ".join(f"{hl(v)} ({v:g})" for v in lv) + ".")
    out.append("\n**Axis indicators**\n\n| " + " | ".join(AXES) + " |\n|" + "---|" * len(AXES) + "\n| " + " | ".join(f"{a[k]:g}" for k in AXES) + " |")
    sets = []   # (key, short heading, tokens)
    head_len = len(out)
    def block(title, trig_text, tokens, tail=""):
        P = predict_std(tokens)
        out.append(f"\n{title}" + (f" ({trig_text})" if trig_text else ""))
        out.append("- **Strongest direct professions:** " + (", ".join(n for n, _ in P["ranked"][:8]) or "none") + ".")
        out.append("- **Supported by (not direct):** " + (", ".join(P["supported"]) or "none") + ".")
        return P
    fallback_needed = False
    for r in rules:
        t = r["spec"]["type"]; short = r.get("short") or r["name"]
        if t == "parivartana":
            ps = parivartana_sets(c)
            if not ps:
                out.append(f"\n**Rule: {r['name']}:** none in this chart."); fallback_needed = True; continue
            for k, st in enumerate(ps, 1):
                ttl = f"**Rule: {r['name']}**" + (f" (set {k})" if len(ps) > 1 else "")
                P = block(ttl, f"{st['pair']}, {st['desc'].split('; ')[-1]}", st["tokens"]); sets.append((f"Parivartana {st['pair']}", f"{short} only ({st['pair']})", P))
        else:
            trig = RULE_TYPES[t](c, r["spec"])
            if not trig:
                out.append(f"\n**Rule: {r['name']}:** no trigger in this chart."); continue
            tk = set().union(*[x for _, x in trig]); P = block(f"**Rule: {r['name']}**", ", ".join(d for d, _ in trig), tk)
            sets.append((short, f"{short} only", P))
    if fallback_needed:
        ss = sambandha_sets(c)
        if not ss: out.append("\n**Fallback: Sambandha:** none in this chart.")
        else:
            out.append(f"\n**Fallback: Sambandha** ({len(ss)} set{'s' if len(ss)>1 else ''})")
            for k, st in enumerate(ss, 1):
                P = block(f"*Set {k}: {st['pair']}*", st["desc"], st["tokens"]); sets.append((f"Sambandha {st['pair']}", f"Sambandha only ({st['pair']})", P))
    # recurring and less frequent (placed before the rule blocks)
    occ = collections.defaultdict(list)
    for key, head, P in sets:
        for n_, sc in P["ranked"]: occ[n_].append(head)
    n = len(sets); rec = []
    if n:
        rec.append("\n**Recurring and less frequent**")
        names = list(occ); keys = [k for k, _, _ in sets]
        for cnt in range(n, 1, -1):
            lst = sorted(x for x in names if len(occ[x]) == cnt)
            lab = (f"Recurring in all {n} ({', '.join(keys)})" if cnt == n and n > 2 else
                   f"Recurring ({' and '.join(keys)})" if cnt == n else f"Recurring in {cnt}")
            rec.append(f"- **{lab}:** " + (", ".join(lst) or "none"))
        for key, head, P in sets:
            lst = sorted(x for x in names if occ[x] == [head])
            rec.append(f"- **Less frequent {head}:** " + (", ".join(lst) or "none"))
    out[head_len:head_len] = rec
    # things to know
    out.append("\n**Things to know**")
    la, lb = ld * 4, (30 - ld) * 4
    if la <= lb: out.append(f"- **Birth time matters.** The lagna is {dm(ld)} into {E.SIGNS[c.asc-1]}; a time about {la:.0f} minutes earlier would move it to {E.SIGNS[(c.asc-2) % 12]}.")
    else: out.append(f"- **Birth time matters.** The lagna is {dm(ld)} into {E.SIGNS[c.asc-1]}; a time about {lb:.0f} minutes later would move it to {E.SIGNS[c.asc % 12]}.")
    crowd = [(h, [q for q in E.PL if q in c.house and c.house[q] == h]) for h in range(1, 13)]
    for h, ps in crowd:
        if len(ps) >= 4: out.append(f"- **{len(ps)} planets in one house.** {', '.join(ps)} sit together in the {ordinal(h)} house.")
    for st in parivartana_sets(c): out.append(f"- **Parivartana is a real exchange.** {st['desc'].split('; ')[0]}.")
    out.append(f"- **Time zone.** Used UTC{offset} as given; it was not checked against the historical zone for that date and place.")
    if edu17 is None: out.append("- **EDU-17** was not given and counts as No; it affects UES and HES only.")
    out.append(f"\nLabels: {LABEL_VERSION}. Engine: {ENGINE_VERSION}.")
    return "\n".join(out)

def read_charts(path):
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8-sig")))
    out = []
    for r in rows:
        if not (r.get("Birth_Date") or "").strip(): continue
        lat, lon = None, None
        if (r.get("Latitude") or "").strip() and (r.get("Longitude") or "").strip():
            lat, lon = parse_coord(r["Latitude"], "lat"), parse_coord(r["Longitude"], "lon")
        else:
            p = parse_place_old(r.get("Birth_Place", ""))
            if p: lat, lon = p
        cid = r.get("Chart_ID") or r.get("Name") or f"row{len(out)+1}"
        if lat is None: print(f"skipped {cid}: no latitude/longitude", file=sys.stderr); continue
        out.append(dict(id=cid, name=r.get("Name") or cid, date=r["Birth_Date"][:10], time=r["Birth_Time"], offset=r["UTC_Offset"], lat=lat, lon=lon,
                        known=(r.get("Known_Profession") or r.get("Actual_Profession") or "")))
    return out

def compile_table(charts, rules, outpath):
    header = ["Chart", "Name", "Lagna"]
    for r in rules: header += [f"{r['id']} triggers", f"{r['id']} top professions"]
    header.append("Known profession (shown only; never used by a prediction)")
    table = []
    for ch in charts:
        try: c, inp, L, dec = build_chart(ch["date"], ch["time"], ch["offset"], ch["lat"], ch["lon"])
        except Exception as e: print(f"skipped {ch['id']}: {e}", file=sys.stderr); continue
        row = [ch["id"], ch["name"], E.SIGNS[c.asc - 1]]
        for r in rules:
            trig = RULE_TYPES[r["spec"]["type"]](c, r["spec"]); P = predict_std(set().union(*[x for _, x in trig]) if trig else set())
            row += [len(trig), "; ".join(n for n, _ in P["ranked"][:5])]
        row.append(ch["known"]); table.append(row)
    with open(outpath, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(table)
    return header, table


MENU = """CAREER-CHART WORKBENCH: what you can do
  1. Look at one chart      Give date, birth time, place (longitude and latitude, or city) and time zone.
  2. Look at many charts    Fill MY_CHARTS_TEMPLATE.csv and say "compile my charts".
  3. See my rules           "Show my rules": lists every stored rule in plain words.
  4. Write a new rule       Tell me the logic in plain words, e.g. "Saturn in the 10th house" or "Moon in a kendra".
  5. Change a rule          I save your change as a new rule with a new number; old numbers never change.
  6. Try one rule only      "Run R4 on this chart" or "compile with R1 and R3".
  7. Compare charts         "Which charts did R2 trigger on?" or "group charts by known profession".
  8. Ask why                "Why did this chart show Dancer?" shows the exact triggers behind a profession.
  9. Scores (optional)      "Show the scores for this chart" (off unless asked).
 10. Get my files back      I return the updated rules.json and compiled tables to keep.
Rules available now: {n}. Labels: """ + LABEL_VERSION + """.
"""

# ------------------------------------------------------------------ command line
def main():
    ap = argparse.ArgumentParser(description="Career-Chart Workbench v1"); sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("chart"); a.add_argument("--name", default="Chart"); a.add_argument("--date", required=True); a.add_argument("--time", required=True)
    a.add_argument("--offset", required=True); a.add_argument("--lat", required=True); a.add_argument("--lon", required=True)
    a.add_argument("--rules", default=None); a.add_argument("--edu17", choices=["Y", "N"])
    a.add_argument("--today"); a.add_argument("--label"); a.add_argument("--tzname")
    b = sub.add_parser("compile"); b.add_argument("--charts", required=True); b.add_argument("--rules", default=None); b.add_argument("--out", default="compiled.csv")
    sub.add_parser("rules"); sub.add_parser("menu"); sub.add_parser("labels")
    # values that start with "-" (UTC offsets such as -07:00, west longitudes) must be glued to their option
    argv, i = [], 1
    while i < len(sys.argv):
        t = sys.argv[i]
        if t in ("--offset", "--lat", "--lon") and i + 1 < len(sys.argv): argv.append(f"{t}={sys.argv[i+1]}"); i += 2
        else: argv.append(t); i += 1
    args = ap.parse_args(argv); rules = load_rules(); prob = validate_rules(rules)
    if prob: sys.exit("rules.json problems:\n" + "\n".join(prob))
    if args.cmd == "labels":
        print(name_index_text()); return
    if args.cmd == "menu":
        print(MENU.format(n=len(rules))); return
    if args.cmd == "rules":
        for r in rules: print(f"{r['id']}  {r['name']}  (owner: {r['owner']}, type: {r['spec']['type']})\n      {r['words']}")
        print("\nAll rules valid."); return
    chosen = select_rules(rules, args.rules)
    if args.cmd == "chart":
        today = datetime.strptime(args.today, "%Y-%m-%d") if args.today else None
        print(std_report(args.label or args.name, args.date, args.time, args.offset, parse_coord(args.lat, "lat"), parse_coord(args.lon, "lon"), chosen, args.tzname, today, args.edu17))
    else:
        charts = read_charts(args.charts); header, table = compile_table(charts, chosen, args.out)
        print(f"{len(table)} charts compiled -> {args.out}\n"); print("| " + " | ".join(header) + " |"); print("|" + "---|" * len(header))
        for row in table[:30]: print("| " + " | ".join(str(x) for x in row) + " |")
        if len(table) > 30: print(f"... and {len(table)-30} more rows in {args.out}")

if __name__ == "__main__":
    main()
