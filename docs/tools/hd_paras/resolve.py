import sys, re, os, json
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
import discstock_vfs as V
v = V.VFS(); S = V.Shaders(v)
def tik_surfs(name, depth=0, out=None):
    out = out if out is not None else []
    t = v.read_name(name)
    if t is None: out.append(("MISSING", name)); return out
    t = t.decode("latin1")
    for l in t.splitlines():
        l = l.split("//")[0].strip()
        m = re.match(r'\$include\s+(\S+)', l)
        if m and depth < 5: tik_surfs(m.group(1), depth+1, out); continue
        m = re.match(r'surface\s+(\S+)\s+shader\s+(\S+)', l, re.I)
        if m: out.append((m.group(1), m.group(2)))
        m = re.match(r'skelmodel\s+(\S+)', l, re.I)
        if m: out.append(("skel", m.group(1)))
    return out
models = sys.argv[1:]
if not models:
    models = [l.strip() for l in open("models.txt") if l.strip()]
rows = {}
for mdl in models:
    for surf, sh in tik_surfs(mdl):
        if surf in ("skel","MISSING"): continue
        if re.search(r'_blood\d|_skin2$', sh): continue
        for kw, img in S.images(sh):
            if img.startswith("$") or img.startswith("*"): continue
            fn, e = v.resolve_image(img)
            sz = v.image_size(e) if e else None
            alts = [(v.short(x[1]), c, v.image_size(x)) for c in v.image_candidates(img) for x in v.all(c)]
            key = (sh, img)
            rows.setdefault(key, {"models": set(), "surf": surf, "img": img, "win": (v.short(e[1]) if e else None, fn, sz), "all": alts})
            rows[key]["models"].add(os.path.basename(mdl))
for (sh, img), r in sorted(rows.items(), key=lambda kv: kv[0][1]):
    print("%-28s %-22s %s\n    WIN %s\n    models %s" % (sh, r["surf"], img, r["win"], sorted(r["models"])))
    for a in r["all"]: print("      ", a)
