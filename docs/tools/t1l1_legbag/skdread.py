import struct, sys
import numpy as np
def read(path):
    b = open(path, "rb").read()
    mag, ver = struct.unpack_from("<4si", b, 0)
    ns, nb, ob, osf, oend = struct.unpack_from("<5i", b, 72)
    out = []
    o = osf
    for s in range(ns):
        ident, name, nT, nV, _, oT, oV, oC, oE, oCI = struct.unpack_from("<4s64s8i", b, o)
        name = name.split(b"\0")[0].decode("latin-1")
        tris = np.frombuffer(b, "<i4", nT * 3, o + oT).reshape(-1, 3)
        p = o + oV; V = []
        for v in range(nV):
            n = struct.unpack_from("<3f", b, p); uv = struct.unpack_from("<2f", b, p + 12)
            nw, nm = struct.unpack_from("<2i", b, p + 20); p += 28 + nm * 16
            pos = np.zeros(3)
            for w in range(nw):
                bi, wt, x, y, z = struct.unpack_from("<if3f", b, p); p += 20
                pos += wt * np.array([x, y, z])
            V.append((pos, uv, n))
        out.append((name, tris, V))
        o += oE
    return ver, out
if __name__ == "__main__":
    ver, S = read(sys.argv[1]); print("ver", ver)
    for name, t, V in S:
        P = np.array([v[0] for v in V]); print(name, len(t), len(V), P.min(0).round(1), P.max(0).round(1))
