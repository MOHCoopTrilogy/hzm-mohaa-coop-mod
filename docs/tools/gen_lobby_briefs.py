#!/usr/bin/env python3
"""gen_lobby_briefs.py - writes coop_mod/lobbybrief.scr from each map's OWN vanilla objective text.

Run from the mod root:  python docs/tools/gen_lobby_briefs.py

For every maps/<map>.scr (+ maps/<map>/*.scr) it collects the objective strings the map registers:
    add_objectives <idx> <status> "text"   |   addobjective <idx> <status> "text"   |   exec global/obj.scr <idx> <status> "text"
where "text" may also be a level.<Var> that the map assigns a literal string to. Duplicates (the same objective is
re-registered at each status change) are dropped, order of first appearance is kept. The same objective in another
spelling counts as the same one (see same()): a counter "[2 left]", a missing full stop, capitals, or the same objective
number with a longer wording; the text with the highest counter wins, else the first one, as the objective menu shows it
at mission start. Maps whose list is built outside maps/ are named in OWNED. Each text is word-wrapped to
WRAP chars and the whole panel is capped at MAXLINES lines. No new art, no invented text.
The generated label  lobbybrief.scr::briefLines <map>  fills level.coop_briefN / level.coop_briefT[1..N]  (N = 0: none).
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WRAP = 34
MAXLINES = 8
CALL = re.compile(r'(?:add_objectives|addobjective|exec\s+global/obj\.scr)\s+(\S+)\s+(\S+)\s+("([^"]*)"|level\.\w+)')
ASSIGN = re.compile(r'level\.(\w+)\s*=\s*"([^"]*)"')


# the objective menu of these maps comes from another file: (file, texts in menu order); every text must stand in that file
OWNED = {
    "t1l2": [("coop_mod/convoy_t1l2.scr", "Ambush and destroy the German supply convoy [4 left]"),
             ("gags/coop_t1l2_objectives.scr", "Destroy the first 88 mm gun"),
             ("gags/coop_t1l2_objectives.scr", "Get through the culvert under the railway"),
             ("gags/coop_t1l2_objectives.scr", "Clear the barn"),
             ("gags/coop_t1l2_objectives.scr", "Assault the compound"),
             ("gags/coop_t1l2_objectives.scr", "Destroy the second 88 mm gun"),
             ("gags/coop_t1l2_objectives.scr", "Regroup and advance through the town")],
    "m2l2c": [("coop_mod/objx_m2l2c.scr", "Destroy U-622"),
              ("coop_mod/objx_m2l2c.scr", "Destroy U-355"),
              ("coop_mod/objx_m2l2c.scr", "Hold the radio room"),
              ("coop_mod/objx_m2l2c.scr", "Exfiltrate through the vents")],
}


def base(t):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\[[^\]]*\]", "", t.lower())).split()


def count(t):
    n = re.search(r"\[\s*(\d+)", t)
    return int(n.group(1)) if n else -1


def same(ia, a, ib, b):
    """is it one objective? equal without counter, full stop and capitals; or the same objective number and one wording
    holds all words of the other, or both open with the same sentence"""
    if base(a) == base(b):
        return True
    if ia != ib or not ia.isdigit():
        return False
    wa, wb = (set(base(x)) - {"a", "an", "the"} for x in (a, b))
    fa, fb = (x.split(". ")[0].rstrip(".").lower() for x in (a, b))
    return wa <= wb or wb <= wa or fa == fb


def files_for(m):
    fs = [os.path.join(ROOT, "maps", m + ".scr")]
    fs += sorted(glob.glob(os.path.join(ROOT, "maps", m, "*.scr")))
    return [f for f in fs if os.path.exists(f)]


def clean(t):
    t = t.encode("ascii", "ignore").decode().replace("\\", "").strip()
    t = re.sub(r"\s+", " ", t)
    return t


def wrap(t):
    out, cur = [], ""
    for w in t.split(" "):
        if cur and len(cur) + 1 + len(w) > WRAP:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out


def collect(m):
    if m in OWNED:
        for f, t in OWNED[m]:
            if t.split(" [")[0] not in open(os.path.join(ROOT, f), encoding="latin-1").read():
                sys.exit("%s: \"%s\" is no longer in %s, correct OWNED" % (m, t, f))
        return [t for f, t in OWNED[m]]
    code = []
    for f in files_for(m):
        for ln in open(f, encoding="latin-1"):
            if ln.strip().startswith("//"):
                continue
            code.append(ln.split("//")[0])
    assigns = {}
    for ln in code:
        for k, v in ASSIGN.findall(ln):
            assigns.setdefault(k, v)
    texts = []
    for ln in code:
        for idx, st, arg, lit in CALL.findall(ln):
            t = lit if arg.startswith('"') else assigns.get(arg[len("level."):], "")
            t = clean(t)
            if len(t) < 6 or "$$" in t:
                continue
            for k, (i2, t2) in enumerate(texts):
                if same(idx, t, i2, t2):
                    if base(t) == base(t2) and count(t) > count(t2):
                        texts[k] = (i2, t)
                    break
            else:
                texts.append((idx, t))
    return [t for i, t in texts]


def main():
    maps = sorted(set(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ROOT, "maps", "*.scr"))))
    maps = [m for m in maps if not m.startswith(("co_lobby", "briefing")) and "precache" not in m and not m.endswith("_arena")]
    blocks, n_maps = [], 0
    for m in maps:
        texts = collect(m)
        if not texts:
            continue
        blocks_t = []
        for t in texts:
            w = wrap(t)
            w[0] = "- " + w[0]
            blocks_t.append([w[0]] + ["  " + x for x in w[1:]])
        total = sum(len(b) for b in blocks_t)
        lines, shown = [], 0
        if total <= MAXLINES:
            for b in blocks_t:
                lines += b
                shown += 1
        else:
            for b in blocks_t:            # whole objectives only, one line kept for "+N more"
                if len(lines) + len(b) > MAXLINES - 1:
                    break
                lines += b
                shown += 1
            lines.append("+%d more" % (len(blocks_t) - shown))
        if not lines:
            continue
        n_maps += 1
        body = "\n".join('\t\tlevel.coop_briefT[%d] = "%s"' % (i + 1, l.replace('"', "'")) for i, l in enumerate(lines))
        blocks.append('\tif( local.m == "%s" ){\n\t\tlevel.coop_briefN = %d\n%s\n\t\tend\n\t}\n' % (m, len(lines), body))
    out = ["//=========================================================================",
           "// GENERATED by docs/tools/gen_lobby_briefs.py - do not edit by hand. [lobbyall 2026-10-19]",
           "// Lobby briefing text = each map's own vanilla objective strings (%d maps). Used by lobby.scr::lobbyBriefDraw." % n_maps,
           "//=========================================================================",
           "briefLines local.m:{", "\tlevel.coop_briefN = 0"] + [b.rstrip("\n") for b in blocks] + ["}end", ""]
    path = os.path.join(ROOT, "coop_mod", "lobbybrief.scr")
    with open(path, "wb") as f:
        f.write("\r\n".join(out).encode("ascii"))
    print("wrote", path, n_maps, "maps")


if __name__ == "__main__":
    main()
