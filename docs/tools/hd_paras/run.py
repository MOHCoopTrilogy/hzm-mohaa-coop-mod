"""run.py <tag> <before|after> <opengl1|opengl2> <comp 1|0>: one muted private client on t1l1 (main screen, 1152x648),
four paratrooper script_models, stills at 60u/150u, imagelist + load timing. Only the PID this starts is stopped."""
import sys, os, re, time, zipfile, shutil, glob
os.environ["ALSOFT_DRIVERS"] = "null"
os.environ["BYO_TEST_RES"] = "primary"
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools\byoaudit"); sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
import byoclient as B
import discstock_vfs as V
tag, mode, rend, comp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
CL = r"H:\hzm_work\paras\client"; MT = CL + r"\home\maintt"; OUT = r"H:\hzm_work\paras\shots\%s" % tag
os.makedirs(MT, exist_ok=True); os.makedirs(OUT, exist_ok=True)
HD = r"H:\hzm_work\paras\zzzzzzzzzz_coop_hd_paras.pk3"
dst = os.path.join(MT, os.path.basename(HD))
if os.path.exists(dst): os.remove(dst)
if mode == "after": shutil.copyfile(HD, dst)
v = V.VFS()
scr = v.read_name("maps/t1l1.scr")
i = scr.index(b"\n", scr.index(b"waitthread coop_mod/main.scr::main")) + 1
scr = scr[:i] + b"\tthread paras/shots.scr::main\n" + scr[i:]
with zipfile.ZipFile(os.path.join(MT, "z" * 40 + "_parastest.pk3"), "w") as z:
    z.writestr("maps/t1l1.scr", scr)
    z.write(r"H:\hzm_work\paras\test\paras\shots.scr", "paras/shots.scr")
for f in glob.glob(MT + r"\screenshots\paras_*"): os.remove(f)
# latched renderer cvars: too many for the 31 '+' budget, so they go in this private home's archived config (exec'd
# before the renderer starts); the client folder is mine, nothing of the user's is touched
os.makedirs(MT + r"\configs", exist_ok=True)
open(MT + r"\configs\omconfig.cfg", "w", newline="\n").write("\n".join("seta %s %s" % kv for kv in [
    ("r_ext_compressed_textures", comp), ("r_picmip", "0"), ("r_texturemode", "GL_LINEAR_MIPMAP_LINEAR"),
    ("r_ext_texture_filter_anisotropic", "1"), ("r_ext_max_anisotropy", "16")]) + "\n")
sets = [("r_uselod", "0")]
t0 = time.time()
with B.Client(map="t1l1", folder=CL, w=1152, h=648, renderer=rend, sets=sets, name="paras", cfg=["set coop_dev 1"]) as c:
    m = c.wait(r"Spawning Entities Done|Sys_Error|Script Error", 400)
    t_spawn = time.time() - t0
    print("spawned", round(t_spawn, 1), m.group(0) if m else None, flush=True)
    time.sleep(8)
    c.join()
    st = len(c.text())
    for _ in range(12):   # coop waits for the player to press fire to spawn (a spectator renders black)
        c.step(["popmenu 0", "+attackprimary", "wait 20", "-attackprimary", "wait 60"])
        if c.wait(r"PARAS wait", 6, st): break
    m = c.wait(r"PARAS done", 700)
    print("done", bool(m), flush=True)
    # imagelist over rcon (a stufftext'd imagelist never reaches the log): collect every reply packet
    import socket
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); so.settimeout(2.0)
    so.sendto(B.MAGIC + b"\x02rcon " + c.pw.encode() + b" imagelist", ("127.0.0.1", c.port))
    chunks = []
    try:
        while True: chunks.append(so.recvfrom(65536)[0][4:].decode("latin-1"))
    except socket.timeout:
        pass
    so.close()
    open(os.path.join(OUT, "imagelist.txt"), "w", encoding="latin-1").write("".join(chunks))
    time.sleep(2)
    txt = c.text()
    open(os.path.join(OUT, "qconsole.log"), "w", encoding="latin-1").write(txt)
for f in glob.glob(MT + r"\screenshots\paras_*"): shutil.move(f, os.path.join(OUT, os.path.basename(f)))
cg = re.findall(r"CL_InitCGame:\s*([\d.]+)\s*seconds", txt)
il = open(os.path.join(OUT, "imagelist.txt"), encoding="latin-1").read() if os.path.exists(os.path.join(OUT, "imagelist.txt")) else ""
mem = re.findall(r"^.*(?:total|MB|texels).*$", il, re.M)[-4:]
ours = [l for l in il.splitlines() if re.search(r"air_coat|air_pt_coat|uk_air_pt_coat|air_pants|air_pt_pants|uk_air_pt_pants", l)]
srv = re.findall(r"Server Initialization Complete ------\s*([\d.]+) seconds", txt)
errs = [l for l in txt.splitlines() if re.search(r"WARNING: (?:Couldn't|could not) (?:find|load).*(air_|uk_|para)|Script Error", l, re.I)]
res = dict(tag=tag, mode=mode, renderer=rend, comp=comp, spawn_wall_s=round(t_spawn, 1), server_init=srv, cgame_init=cg, mem=mem, ours=ours, errs=errs[:10],
           shots=sorted(os.path.basename(f) for f in glob.glob(OUT + r"\paras_*")))
import json; open(os.path.join(OUT, "result.json"), "w").write(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
