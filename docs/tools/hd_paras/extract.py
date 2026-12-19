import sys,os,io; sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
import discstock_vfs as V
from PIL import Image
v=V.VFS()
OUT=r"H:\hzm_work\paras\src"
T=["textures/models/human/usmaps/airborne/air_coat","textures/models/human/usmaps/airborne/air_pants","textures/models/human/usmaps/airborne/air_gear",
"textures/models/human/usmaps/airborne/air_helm",
"textures/models/human/usa_paratrooper/air_pt_coat","textures/models/human/usa_paratrooper/air_pt_pants",
"textures/models/human/uk_paratrooper/uk_air_pt_coat","textures/models/human/uk_paratrooper/uk_air_pt_pants",
"textures/models/human/viewsleeves/sv_us_airborne","textures/models/human/viewsleeves/sv_us_army_101st",
"textures/models/human/brit-beret/beret","textures/models/human/pt_hands",
"textures/models/human/usmaps/airborne/aircoat_101st_1","textures/models/human/usmaps/airborne/aircoat_101st_2","textures/models/human/usmaps/airborne/aircoat_101st_ssgt","textures/models/human/usmaps/airborne/aircoat_101st",
"textures/models/human/usmaps/airborne/air_coat_blood1","textures/models/human/uk_paratrooper/uk_air_pt_coat_blood1","textures/models/human/usa_paratrooper/air_pt_coat_blood1"]
for t in T:
    for ext in ("dds","jpg","tga"):
        for e in v.all(t+"."+ext):
            nm=os.path.basename(t)+"__"+v.short(e[1]).replace(".pk3","")+"__"+os.path.basename(os.path.dirname(e[1]))+"."+ext
            d=v.read(e)
            try:
                im=Image.open(io.BytesIO(d)); im.load()
                im.convert("RGBA" if im.mode in("RGBA","LA","P") else "RGB").save(os.path.join(OUT,os.path.splitext(nm)[0]+"_"+ext+".png"))
                print(nm,im.size,im.mode)
            except Exception as ex: print("FAIL",nm,ex)
