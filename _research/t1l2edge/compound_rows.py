"""Do the sandbags and the men of gags/coop_t1l2_compound.scr keep out of the ways of the AI?   (run lanes.py first)
Reads the cp_row lines and the men's places out of the script itself: distance of each from the nearest way between two path nodes."""
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open("lanes.json"))["l"]
s = open(os.path.join(HERE, "..", "..", "gags", "coop_t1l2_compound.scr"), encoding="latin-1").read()


def dist(p, a, b):
    t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / max(1, (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)
    t = max(0, min(1, t))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


def lane(ps):
    return min(dist(p, l[0][:2], l[1][:2]) for p in ps for l in L)


bad = 0
for x, y, yaw, mains in (map(float, m) for m in re.findall(r"cp_row \( (\S+) (\S+) \S+ \) (\S+) (\d)", s)):
    r, h = math.radians(yaw), 52 * mains + 51
    c = lane([(x + f * math.cos(r) - h * k / 8 * math.sin(r), y + f * math.sin(r) + h * k / 8 * math.cos(r)) for f in (-16, 0, 12) for k in range(-8, 9)])
    bad += c < 36
    print("row  (%d, %d) yaw %d, %d u long: %.0f u from a way" % (x, y, yaw, 2 * h, c))
for n, x, y in re.findall(r"(local\.[os]\[\d\]) = \( (\S+) (\S+) ", s):
    c = lane([(float(x), float(y))])
    bad += c < 36
    print("man  %s (%s, %s): %.0f u from a way" % (n, x, y, c))
print("ok" if not bad else "%d IN A WAY" % bad)
