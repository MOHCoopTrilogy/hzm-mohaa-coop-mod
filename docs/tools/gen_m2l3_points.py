"""gen_m2l3_points.py - writes docs/tools/objx_points_m2l3.json for placement_audit.py from finale_m2l3_data.scr (kit, tanks, rocket crate, cover clusters)."""
import re, json
D = open("H:/hzm_work/norway_finale_mod/coop_mod/finale_m2l3_data.scr").read()
def vec(name, i=None):
    pat = r"level\.%s%s = \( (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) \)" % (name, r"\[%d\]" % i if i else "")
    m = re.search(pat, D)
    return [float(x) for x in m.groups()]
def num(name, i):
    return float(re.search(r"level\.%s\[%d\] = (-?[\d.]+)" % (name, i), D).group(1))
tn = int(re.search(r"fd_tk_n = (\d+)", D).group(1))
cn = int(re.search(r"fd_cv_n = (\d+)", D).group(1))
obj = []
obj.append({"id": "kit", "items": [{"kind": "kit", "model": "models/static/exp_crate1.tik", "pos": vec("fd_kit_pos")}]})
obj.append({"id": "tanks", "items": [{"kind": "target", "model": "models/static/fuel_tanks.tik", "scale": num("fd_tk_scale", i), "pos": vec("fd_tk_pos", i)} for i in range(1, tn + 1)]})
obj.append({"id": "rocket", "items": [{"kind": "pickup", "model": "models/items/panzerschreck.tik", "pos": vec("fd_ht_crate")}]})
obj.append({"id": "cover", "items": [{"kind": "cover", "model": "models/static/nazi_crate.tik", "pos": vec("fd_cv_pos", i)} for i in range(1, cn + 1)]})
json.dump({"m2l3": {"note": "Norway finale placements (generated)", "objectives": obj}}, open("C:/mohaa-coop-dev/docs/tools/objx_points_m2l3.json", "w"), indent=1)
print("ok", tn, cn)
