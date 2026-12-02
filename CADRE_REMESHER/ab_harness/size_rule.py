"""Read a remesher's sizing rule off its output: quad size against how fast the sculpt turns.

Output meshes only. For every quad: its length in each of its two directions, and how many degrees
the sculpt's surface turns along each direction, probed at one fixed scale per shape so that every
tool is read with the same ruler. Also the ramp: how much a quad's length differs from the next
quad's along the same strip.

blender -b --factory-startup --python size_rule.py -- <out.npz> <ref_world.obj> <asked> <result.obj> [...]

Units: L0 = sqrt(sculpt area / asked), the edge of an even quad at the typed count. Sizes are in L0,
bend is in degrees per L0.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_common import *
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def tri_area(verts, faces):
    V = np.array(verts)
    a = 0.0
    for f in faces:
        for k in range(1, len(f) - 1):
            a += 0.5 * np.linalg.norm(np.cross(V[f[k]] - V[f[0]], V[f[k + 1]] - V[f[0]]))
    return a


class Probe:
    def __init__(self, ref_path, asked):
        verts, faces = read_obj(ref_path)
        self.bvh = BVHTree.FromPolygons(verts, faces)
        self.area = tri_area(verts, faces)
        self.L0 = float(np.sqrt(self.area / asked))
        self.h = 0.25 * self.L0          # half-width of the bend probe
        self.r = 0.10 * self.L0          # normal averaged over this radius

    def normal(self, p, a, b):
        n = np.zeros(3)
        loc = None
        for off in (0 * a, self.r * a, -self.r * a, self.r * b, -self.r * b):
            hit = self.bvh.find_nearest(Vector(p + off))
            if hit[0] is None:
                continue
            n += np.array(hit[1])
            if loc is None:
                loc = np.array(hit[0])
        L = np.linalg.norm(n)
        return (n / L if L > 0 else n), (loc if loc is not None else p)

    def bend(self, c, d, o):
        """Degrees the surface turns per L0 when walking along d through c."""
        n1, p1 = self.normal(c + self.h * d, d, o)
        n2, p2 = self.normal(c - self.h * d, d, o)
        span = np.linalg.norm(p1 - p2)
        if span < 1e-12:
            return 0.0
        dd = (p1 - p2) / span
        return float(np.degrees(abs(np.dot(n1 - n2, dd)) / span * self.L0))


def read(path, probe):
    verts, faces = read_obj(path)
    V = np.array(verts)
    quads = [f for f in faces if len(f) == 4]
    Q = np.array(quads, dtype=np.int64)
    A, B, C, D = V[Q[:, 0]], V[Q[:, 1]], V[Q[:, 2]], V[Q[:, 3]]
    m_ab, m_bc, m_cd, m_da = 0.5 * (A + B), 0.5 * (B + C), 0.5 * (C + D), 0.5 * (D + A)
    cen = 0.25 * (A + B + C + D)
    u = m_bc - m_da
    v = m_cd - m_ab
    Lu = np.linalg.norm(u, axis=1)
    Lv = np.linalg.norm(v, axis=1)
    uh = u / np.maximum(Lu, 1e-12)[:, None]
    vh = v / np.maximum(Lv, 1e-12)[:, None]
    Tu = np.array([probe.bend(cen[i], uh[i], vh[i]) for i in range(len(Q))])
    Tv = np.array([probe.bend(cen[i], vh[i], uh[i]) for i in range(len(Q))])

    # ramp: two quads sharing an edge, each one's length ACROSS that edge
    edge_q = {}
    for qi, f in enumerate(quads):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            edge_q.setdefault((a, b) if a < b else (b, a), []).append((qi, k))
    ramp = []
    for fl in edge_q.values():
        if len(fl) == 2:
            (q1, k1), (q2, k2) = fl
            l1 = Lv[q1] if k1 % 2 == 0 else Lu[q1]     # edges 0,2 are crossed by v; 1,3 by u
            l2 = Lv[q2] if k2 % 2 == 0 else Lu[q2]
            ramp.append(max(l1, l2) / max(min(l1, l2), 1e-12))
    return {
        'faces': len(faces), 'quads': len(quads),
        'Lu': Lu / probe.L0, 'Lv': Lv / probe.L0, 'Tu': Tu, 'Tv': Tv,
        'ramp': np.array(ramp),
    }


if __name__ == '__main__':
    a = args_after_dashes()
    out, ref_path, asked = a[0], a[1], int(a[2])
    probe = Probe(ref_path, asked)
    save = {'L0': probe.L0, 'area': probe.area}
    for p in a[3:]:
        name = os.path.basename(p).replace('.obj', '')
        try:
            r = read(p, probe)
        except Exception as e:
            import traceback; traceback.print_exc()
            print("SIZE RULE FAIL", p, e)
            continue
        for k, val in r.items():
            save[name + '|' + k] = val
        print("SIZE RULE", name, r['faces'])
    np.savez_compressed(out, **save)
