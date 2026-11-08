#!/usr/bin/env python3
"""
gen_joincard.py - build the JOIN CARD table (coop_mod/joincard_table.scr) from docs/tools/joincard_titles.tsv.

The card a joining spectator sees when there is nobody alive to follow: mission, a catchy level title, a line under it
(a verbatim in-game subtitle or a short context line), the player's rank and name, the real place and the date.

The TSV is the only thing a person edits (one row per level). This script CHECKS every row against the retail game
before it writes anything, and refuses to write on any failure:
  - a `dialog` line must be a verbatim subtitle in ubersound/uberdialog.scr (main/Pak0, mainta/pak4, maintt/pak1);
    its alias is reported as the source;
  - the place (the part before the first comma, and the part after it) must appear in the map's own worldspawn
    message, in the game's own title-card text for that map, or in PLACE_EVIDENCE (retail asset names, cited);
  - a title must not repeat a Service Record challenge title (coop_mod/*.scr chal_def);
  - no character the script parser or the wire cannot carry (" | ~ ^, em dash, non-ASCII).
The mission name comes from the briefing's worldspawn message for Allied Assault ("Briefing 2 - Scuttling the U-529")
and from the level worldspawn prefix / ORDER.md for Spearhead and Breakthrough.

USAGE   python docs/tools/gen_joincard.py [--game <GOG root>] [--md <TITLES.md path>] [--check]
"""
import argparse, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", ".."))
TSV = os.path.join(HERE, "joincard_titles.tsv")
OUT = os.path.join(MOD, "coop_mod", "joincard_table.scr")
GAME = r"G:/GOG/Medal of Honor - Allied Assault War Chest"

# The game's own title cards (textures/gametext/<map>_ScreenText*.tga, june6, christmas_eve ...). Images, so their text
# is transcribed here once, verbatim; it is evidence for the place and the date of those maps.
CARD_TEXT = {
    "m3l1a": "June 6, 1944 | Omaha Beach: Charlie Sector 0635 hrs",
    "e1l1": "February 20, 1943 | Kasserine Pass | North Africa",
    "e1l3": "April 20, 1943 | Bizerte | Tunisia",
    "e2l1": "July 10, 1943 | Somewhere Above Sicily | Italy",
    "e3l1": "January 12, 1944 | Monte Cassino | Italy",
    "e3l3": "January 22, 1944 | Anzio | Italy",
    "e3l4": "September 28, 1944 | Monte Battaglia | Central Italy",
    "t1l1": "June 6, 1944 | Normandy, France | D-Day | 3,000 Feet",
    "t2l1": "December 24, 1944 | Ardennes Forest | Belgium",
    "t2l4": "Christmas Morning | Allied Line | Ardennes Forest | Belgium",
    "t3l1": "Berlin | Heart of the German Empire | 0430 Hours",
}
# Place names a map's own text does not carry, with the retail asset that does.
PLACE_EVIDENCE = {
    "arzew": "main/Pak1 textures/mohmenu/arzew.tga + briefing/arzewaerial.tga (AA mission 1 menu art)",
    "algeria": "Operation Torch landed at Arzew, Algeria (main/Pak1 textures/mohmenu/arzew.tga)",
    "north africa": "e1l1 title card 'North Africa'; AA mission 1 is Operation Torch",
    "trondheim": "m2l3 worldspawn 'Escape from Trondheim'; main/Pak1 textures/mohmenu/trondheim.tga (AA mission 2 menu art)",
    "norway": "Trondheim is in Norway (main/Pak1 textures/mohmenu/trondheim.tga)",
    "normandy": "m3l1a / t1l1 title cards; worldspawn t1l1 'Normandy'",
    "france": "t1l1 title card 'Normandy, France'",
    "brittany": "main/Pak1 textures/mohmenu/briefing/brestmap.tga (AA mission 5 briefing map of Brest, Brittany)",
    "siegfried line": "m6l1a/b worldspawn 'The Siegfried Forest'; main/Pak1 textures/mohmenu/siegfried.tga",
    "germany": "AA mission 6 crosses the Siegfried Line into Germany (textures/mohmenu/siegfried.tga); t3l1 card 'German Empire'",
    "tunisia": "worldspawn 'Tunisia - ...' (e1l1-e1l4)",
    "sicily": "worldspawn 'Sicily - ...' (e2l1-e2l3)",
    "italy": "worldspawn 'Italy - ...' (e3l1-e3l4); e2l1 title card 'Italy'",
    "belgium": "t2l1 / t2l4 title cards 'Belgium'",
}
MISSION = {  # prefix -> (game, mission number, name when the briefing worldspawn has none)
    "m1": ("ALLIED ASSAULT", 1, None), "m2": ("ALLIED ASSAULT", 2, None), "m3": ("ALLIED ASSAULT", 3, None),
    "m4": ("ALLIED ASSAULT", 4, None), "m5": ("ALLIED ASSAULT", 5, None), "m6": ("ALLIED ASSAULT", 6, None),
    "e1": ("BREAKTHROUGH", 1, "Tunisia"), "e2": ("BREAKTHROUGH", 2, "Sicily"), "e3": ("BREAKTHROUGH", 3, "Italy"),
    "t1": ("SPEARHEAD", 1, "Normandy"), "t2": ("SPEARHEAD", 2, "Bastogne"), "t3": ("SPEARHEAD", 3, "Berlin"),
}
DIALOG_PAKS = [("main", "Pak0.pk3"), ("mainta", "pak4.pk3"), ("maintt", "pak1.pk3")]


def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def load_game(root):
    ws, subs = {}, []
    for d in ("main", "mainta", "maintt"):
        for f in sorted(os.listdir(os.path.join(root, d))):
            if not (f.lower().startswith("pak") and f.lower().endswith(".pk3")):
                continue
            z = zipfile.ZipFile(os.path.join(root, d, f))
            for n in z.namelist():
                nl = n.lower()
                if nl.startswith("maps/") and nl.endswith(".bsp"):
                    b = z.read(n)
                    m = re.search(rb'\{[^{}]*"classname" "worldspawn"[^{}]*\}', b)
                    mm = m and re.search(rb'"message" "([^"]*)"', m.group(0))
                    ws[nl[5:-4]] = mm.group(1).decode("latin1") if mm else ""
                elif (d, f) in DIALOG_PAKS and nl == "ubersound/uberdialog.scr":
                    for m in re.finditer(r'(?im)^\s*alias(?:cache)?\s+(\S+)\s+(\S+).*?subtitle\s+"([^"]+)"',
                                         z.read(n).decode("latin1")):
                        subs.append((m.group(1) + " (" + m.group(2) + ")", norm(m.group(3))))
    return ws, subs


def challenge_titles():
    t = set()
    cm = os.path.join(MOD, "coop_mod")
    for f in os.listdir(cm):
        if f.endswith(".scr"):
            for m in re.finditer(r'chal_def\s+"[^"]*"\s+"[^"]*"\s+"([^"]*)"', open(os.path.join(cm, f), encoding="latin1").read()):
                t.add(m.group(1).strip().lower())
    return t


def level_title(ws, mission):
    """worldspawn message minus a leading '<mission or region> - '; empty when it is only a place (SH)."""
    t = ws.strip()
    if " - " in t:
        head, tail = t.split(" - ", 1)
        if head.lower() in (mission.lower(), "tunisia", "sicily", "italy"):
            t = tail
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", default=GAME)
    ap.add_argument("--md")
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    a = ap.parse_args()

    ws, subs = load_game(a.game)
    chal = challenge_titles()
    rows, errs = [], []
    for ln, line in enumerate(open(TSV, encoding="utf-8"), 1):
        if line.startswith("#") or not line.strip() or line.startswith("map\t"):
            continue
        c = line.rstrip("\n").split("\t")
        if len(c) != 12:
            errs.append(f"line {ln}: {len(c)} columns, want 12")
            continue
        r = dict(zip(("map", "title", "sub", "kind", "speaker", "location", "date", "datesrc", "time", "timesrc", "unit", "unitsrc"), c))
        if not re.fullmatch(r"(January|February|March|April|May|June|July|August|September|October|November|December) [1-9]\d?, 19[34]\d", r["date"]):
            errs.append(f"{r['map']}: date must be a full day like 'February 12, 1943': {r['date']!r}")
        if not re.fullmatch(r"([01]\d|2[0-3])[0-5]\d", r["time"]):
            errs.append(f"{r['map']}: time must be 24-hour hhmm: {r['time']!r}")
        for k in ("datesrc", "timesrc", "unitsrc", "unit"):
            if not r[k].strip():
                errs.append(f"{r['map']}: {k} is empty")
        mp = r["map"]
        for k in ("title", "sub", "speaker", "location", "date", "unit"):
            v = r[k]
            if any(ch in v for ch in '"|~^') or any(ord(ch) > 126 for ch in v):
                errs.append(f"{mp}: {k} has a character the script/wire cannot carry: {v!r}")
        if mp not in ws:
            errs.append(f"{mp}: no such map in the retail paks")
            continue
        if r["title"].strip().lower() in chal:
            errs.append(f"{mp}: title {r['title']!r} repeats a Service Record challenge title")
        r["alias"] = ""
        if r["kind"] == "dialog":
            q = norm(r["sub"])
            hit = [al for al, s in subs if q in s]
            if not hit:
                errs.append(f"{mp}: dialog line not found verbatim in uberdialog: {r['sub']!r}")
            else:
                own = [h for h in hit if ("/" + mp[:4] + "/") in h.lower() or ("/" + mp + "/") in h.lower()]
                r["alias"] = (own or hit)[0]
        elif r["kind"] != "context":
            errs.append(f"{mp}: kind must be dialog or context")
        ev = (ws[mp] + " | " + CARD_TEXT.get(mp, "")).lower()
        for part in [p.strip().lower() for p in r["location"].split(",")]:
            if part not in ev and part not in PLACE_EVIDENCE:
                errs.append(f"{mp}: place {part!r} is not in worldspawn/title card/PLACE_EVIDENCE")
        game, num, mname = MISSION[mp[:2]]
        if mname is None:
            b = ws.get(f"briefing/briefing{mp[1]}", "")
            mname = b.split(" - ", 1)[1] if " - " in b else ""
            if not mname:
                errs.append(f"{mp}: briefing worldspawn gave no mission name")
        r["kicker"] = f"{game} - MISSION {num}"
        r["mission"] = mname
        r["level"] = level_title(ws[mp], mname)
        if norm(r["level"]) == norm(r["location"].split(",")[0]) or norm(r["level"]) == norm(mname):
            r["level"] = ""  # SH worldspawn is only the place
        r["ws"] = ws[mp]
        rows.append(r)
    if errs:
        print("\n".join("ERROR " + e for e in errs))
        sys.exit(1)
    print(f"{len(rows)} levels OK")
    if a.check:
        return

    out = ["//=========================================================================",
           "// joincard_table.scr - GENERATED by docs/tools/gen_joincard.py from docs/tools/joincard_titles.tsv. DO NOT EDIT.",
           "// Per-level join-card text (coop_mod/joincard.scr). Edit the TSV and re-run the generator.",
           "//=========================================================================",
           "", "jc_table:{"]
    for r in rows:
        k = r["map"]
        sub = r["sub"] if r["kind"] == "context" else r["sub"]
        out.append(f'\tlevel.coop_jcKicker["{k}"] = "{r["kicker"]}"')
        out.append(f'\tlevel.coop_jcMission["{k}"] = "{r["mission"]}"')
        out.append(f'\tlevel.coop_jcLevel["{k}"] = "{r["level"]}"')
        out.append(f'\tlevel.coop_jcTitle["{k}"] = "{r["title"]}"')
        out.append(f'\tlevel.coop_jcSub["{k}"] = "{sub}"')
        out.append(f'\tlevel.coop_jcSpeaker["{k}"] = "{r["speaker"] if r["kind"] == "dialog" else ""}"')
        out.append(f'\tlevel.coop_jcQuote["{k}"] = {1 if r["kind"] == "dialog" else 0}')
        out.append(f'\tlevel.coop_jcPlace["{k}"] = "{r["location"]}"')
        out.append(f'\tlevel.coop_jcDate["{k}"] = "{r["date"]} - {r["time"]} hrs"')
        out.append(f'\tlevel.coop_jcUnit["{k}"] = "{r["unit"]}"')
    out += ["}end", ""]
    with open(OUT, "w", encoding="ascii", newline="\r\n") as f:
        f.write("\n".join(out))
    print("wrote", OUT)

    if a.md:
        md = ["# Join card - one per campaign level", "",
              "Generated by `hzm-mohaa-coop-mod/docs/tools/gen_joincard.py` from `docs/tools/joincard_titles.tsv` "
              "(edit the TSV, re-run). The card shows, one line at a time: **title**, the player's coop rank + name, **unit**, "
              "**location**, **date - time hrs**. The line-under-the-title column is kept in the TSV but no longer drawn "
              "(user, 2026-11-08). Every place was checked against the map's worldspawn message, the game's own title-card "
              "text or a cited retail asset. A date or time marked *game* is the game's own; *chosen* is picked to fit the "
              "map's sky, history and the order of the mission's levels.", "",
              "| Map | Mission - level | Title | Unit | Location | Date - time | Date source | Time source | Unit source | Kept line (not drawn) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            line = f'"{r["sub"]}"' + (f' - {r["speaker"]}' if r["speaker"] else "") if r["kind"] == "dialog" else f'*{r["sub"]}*'
            md.append(f'| {r["map"]} | {r["mission"]}{" - " + r["level"] if r["level"] else ""} | **{r["title"]}** | {r["unit"]} | '
                      f'{r["location"]} | {r["date"]} - {r["time"]} hrs | {r["datesrc"]} | {r["timesrc"]} | {r["unitsrc"]} | {line} |')
        os.makedirs(os.path.dirname(os.path.abspath(a.md)), exist_ok=True)
        with open(a.md, "w", encoding="utf-8") as f:
            f.write("\n".join(md) + "\n")
        print("wrote", a.md)


if __name__ == "__main__":
    main()
