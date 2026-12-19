"""ESRGAN 4x (discstock recipe: wrap-pad, one process per image, colour match) of the stock sheets the engine loads."""
import sys, os, subprocess, numpy as np
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools"); sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools\ea")
import flupscale as FU
from PIL import Image
ESR = r"C:\mohaa-coop-dev\_tools\realesrgan\realesrgan-ncnn-vulkan.exe"
W = r"H:\hzm_work\paras\up"
def esrgan(rgb, tag):
    ti, to = os.path.join(W, tag + "_in.png"), os.path.join(W, tag + "_out.png")
    Image.fromarray(rgb).save(ti)
    if os.path.exists(to): os.remove(to)
    subprocess.run([ESR, "-i", ti, "-o", to, "-n", "realesrgan-x4plus", "-s", "4", "-t", "256", "-j", "1:1:1", "-f", "png"],
                   cwd=os.path.dirname(ESR), capture_output=True, timeout=1200, creationflags=0x08000000 | 0x00000040)
    return np.asarray(Image.open(to).convert("RGB"))
def up4(rgb, tag):
    h, w = rgb.shape[:2]; pw, ph = w // 8, h // 8
    pad = np.pad(rgb, ((ph, ph), (pw, pw), (0, 0)), mode="wrap")
    out = esrgan(pad, tag)
    up = out[ph*4:ph*4+h*4, pw*4:pw*4+w*4]
    return FU.colour_match(up, rgb)
S = r"H:\hzm_work\paras\src"
jobs = {"air_coat": "air_coat__pak1__maintt_tga.png", "air_pants": "air_pants__Pak2__main_tga.png",
        "air_pt_coat": "air_pt_coat__pak1__maintt_jpg.png", "air_pt_pants": "air_pt_pants__pak1__maintt_jpg.png",
        "uk_air_pt_coat": "uk_air_pt_coat__pak1__maintt_jpg.png", "uk_air_pt_pants": "uk_air_pt_pants__pak1__maintt_jpg.png"}
for k in (sys.argv[1:] or jobs):
    o = os.path.join(W, k + "_x4.png")
    if os.path.exists(o): continue
    rgb = np.asarray(Image.open(os.path.join(S, jobs[k])).convert("RGB"))
    up = up4(rgb, k); Image.fromarray(up).save(o); print(k, rgb.shape, "->", up.shape, flush=True)
    if rgb.shape[0] <= 256:   # second pass for the 256 sheets: 1024 -> 4096 -> box to 2048
        up2 = up4(up, k + "b")
        Image.fromarray(up2).resize((up.shape[1]*2, up.shape[0]*2), Image.LANCZOS).save(os.path.join(W, k + "_x8.png")); print(k, "x8 done", flush=True)
