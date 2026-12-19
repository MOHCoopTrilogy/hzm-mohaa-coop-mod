"""Stage + pack zzzzzzzzzz_coop_hd_paras.pk3: the repainted paratrooper sheets as DXT1 .dds (full mip chain, the
upscale_discstock recipe) plus a .jpg twin for r_ext_compressed_textures 0, then prove from a model of the engine VFS
that every member wins (no later pak holds any image candidate of the same name)."""
import io, os, struct, sys, zipfile, json
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
import discstock_vfs as V
from PIL import Image
OUT = r"H:\hzm_work\paras\out"; STAGE = r"H:\hzm_work\paras\stage"
PAK = r"H:\hzm_work\paras\zzzzzzzzzz_coop_hd_paras.pk3"
PAKNAME = os.path.basename(PAK)
# sheet -> (texture path without extension, size shipped)
ROWS = {
 "air_coat": ("textures/models/human/usmaps/airborne/air_coat", 2048),
 "air_pants": ("textures/models/human/usmaps/airborne/air_pants", 2048),
 "air_pt_coat": ("textures/models/human/usa_paratrooper/air_pt_coat", 2048),
 "air_pt_pants": ("textures/models/human/usa_paratrooper/air_pt_pants", 2048),
 "uk_air_pt_coat": ("textures/models/human/uk_paratrooper/uk_air_pt_coat", 2048),
 "uk_air_pt_pants": ("textures/models/human/uk_paratrooper/uk_air_pt_pants", 2048),
 # the discstock air_helm.dds is 1536x1536, the one non-power-of-two .dds in that pak: gl1 cannot resample a compressed
 # NPOT upload and draws rainbow noise on every US airborne helmet; the same art resampled to 2048 here (out/air_helm.png
 # = the discstock image decoded)
 "air_helm": ("textures/models/human/usmaps/airborne/air_helm", 2048),
}
for c, p in (("air_coat", "textures/models/human/usmaps/airborne/air_coat"), ("air_pt_coat", "textures/models/human/usa_paratrooper/air_pt_coat"),
             ("uk_air_pt_coat", "textures/models/human/uk_paratrooper/uk_air_pt_coat")):
    for i in (1, 2, 3):
        ROWS["%s_blood%d" % (c, i)] = ("%s_blood%d" % (p, i), 1024)

def save_dds_mipped(img, path, fmt="DXT1"):
    levels = []; w, h = img.size; cur = img
    while True:
        buf = io.BytesIO(); cur.save(buf, format="DDS", pixel_format=fmt); levels.append(buf.getvalue())
        if w == 1 and h == 1: break
        w, h = max(1, w // 2), max(1, h // 2); cur = img.resize((w, h), Image.LANCZOS)
    head = bytearray(levels[0][:128])
    struct.pack_into("<I", head, 8, struct.unpack_from("<I", head, 8)[0] | 0x20000)
    struct.pack_into("<I", head, 28, len(levels))
    struct.pack_into("<I", head, 108, struct.unpack_from("<I", head, 108)[0] | 0x8 | 0x400000)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(bytes(head))
        for lv in levels: f.write(lv[128:])

def stage():
    for k, (tp, size) in ROWS.items():
        im = Image.open(os.path.join(OUT, k + ".png")).convert("RGB")
        if im.size != (size, size): im = im.resize((size, size), Image.LANCZOS)
        save_dds_mipped(im, os.path.join(STAGE, tp + ".dds"))
        os.makedirs(os.path.dirname(os.path.join(STAGE, tp)), exist_ok=True)
        im.save(os.path.join(STAGE, tp + ".jpg"), quality=92, subsampling=0, optimize=True)
        print("staged", tp, size)

def build():
    files = []
    for root, _, fs in os.walk(STAGE):
        for f in fs:
            p = os.path.join(root, f); files.append((os.path.relpath(p, STAGE).replace(os.sep, "/"), p))
    files.sort()
    tmp = PAK + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel, p in files:
            zi = zipfile.ZipInfo(rel, date_time=(1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16; z.writestr(zi, open(p, "rb").read())
    if os.path.exists(PAK): os.remove(PAK)
    os.rename(tmp, PAK)
    print("packed %d files -> %s (%.1f MB)" % (len(files), PAK, os.path.getsize(PAK) / 1048576.0))

def prove():
    """every image this pak ships must be what R_LoadImage resolves, with compression on (.dds first) and off"""
    v = V.VFS()
    gd = os.path.join(V.LIVE_BASE, "maintt"); hd = os.path.join(V.LIVE_HOME, "maintt")
    order = []   # the real search order with this pak dropped into <home>/maintt
    for root in (gd, hd):
        ns = [f for f in os.listdir(root) if f.lower().endswith(".pk3") and f.lower() != PAKNAME.lower()]
        if root == hd: ns.append(PAKNAME)
        order += [(root, n) for n in sorted(ns, key=str.lower)]
    pos = {(r, n.lower()): i for i, (r, n) in enumerate(order)}
    mine = pos[(hd, PAKNAME.lower())]
    bad = []
    for k, (tp, _) in ROWS.items():
        for ext in ("dds", "jpg", "tga", "png"):
            for e in v.all(tp + "." + ext):
                r = os.path.dirname(e[1]); i = pos.get((r, os.path.basename(e[1]).lower()))
                if i is not None and i > mine: bad.append((tp + "." + ext, os.path.basename(e[1])))
    print("later paks holding a shipped name:", bad or "none")
    return not bad

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "all"
    if a in ("all", "stage"): stage()
    if a in ("all", "pack"): build()
    if a in ("all", "prove"): sys.exit(0 if prove() else 1)
