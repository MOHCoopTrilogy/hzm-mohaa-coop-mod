"""gen_officer_bar_icon.py <coop_officer_icon.tga> <out coop_officer_bar.tga>   [bug-15099]
The officer eagle for the compass bar (shader textures/hud/coop_officer_bar). The overhead icon is 256x128 art without
mipmaps; at 34x17 px it falls apart. This crops it to the drawing, lifts and sharpens the gold, thickens the dark rim and
writes 128x64 with alpha, bottom-up (the loader ignores the top-down bit), for a shader with mipmaps."""
import sys
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

W, H, RIM = 128, 64, 4


def main(src, dst):
    im = Image.open(src).convert("RGBA")
    a = im.getchannel("A").point(lambda v: 255 if v > 150 else 0)
    im = im.crop(a.getbbox())
    a = im.getchannel("A").point(lambda v: max(0, min(255, (v - 110) * 2)))
    iw, ih = W - 2 * RIM, H - 2 * RIM
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.25).point(lambda v: min(255, int(v * 1.55 + 14)))
    rgb = rgb.resize((iw, ih), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 90, 0))
    a = a.resize((iw, ih), Image.LANCZOS)
    alpha = Image.new("L", (W, H), 0)
    alpha.paste(a, (RIM, RIM))
    rim = alpha.filter(ImageFilter.MaxFilter(2 * RIM - 1)).filter(ImageFilter.GaussianBlur(1.0)).point(lambda v: int(v * 0.88))
    art = Image.new("RGB", (W, H), (0, 0, 0))
    art.paste(rgb, (RIM, RIM))
    col = Image.composite(art, Image.new("RGB", (W, H), (0, 0, 0)), alpha)
    col.putalpha(ImageChops.lighter(alpha, rim))
    r, g, b, al = col.transpose(Image.FLIP_TOP_BOTTOM).split()
    body = Image.merge("RGBA", (b, g, r, al)).tobytes()
    head = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, W, 0, H, 0, 32, 8])
    open(dst, "wb").write(head + body)


if __name__ == "__main__":
    main(*sys.argv[1:3])
