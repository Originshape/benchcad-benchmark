"""The determinacy gate's evidence: one CadQuery rebuild per candidate row,
written from the row's text alone (description + key_parameters, the text that
becomes input/spec.md) before its reference FCStd was opened.

    uv run python tools/text2part/rebuilds.py <out dir> [ids...]   -> <out dir>/<id>.step

gate.py then scores each against the converted reference with part_v1. A text
that admits more than one part shows up as a rebuild below 1.0, and such a row
does not become a case. Measured 2026-12-12 (each case's case.json `gates`):
1.0 on ten rows, 0.9985 and 0.9997 on the two spur gears (tooth construction),
and two rows rejected -- 14da78600e disc spring 0.948 (what "perpendicular
thickness" means for the section) and b849a4d94e rear drive shaft 0.851 (the
reference's flanges sit outside the 1000 mm shaft_length, which the text does
not say).
"""
import math
import sys
from pathlib import Path

import cadquery as cq


def gear_profile(m, z, alpha_deg=20.0, n=24):
    """Closed polyline (list of (x, y)) of a standard involute spur gear, x = 0."""
    a = math.radians(alpha_deg)
    rp = m * z / 2
    rb = rp * math.cos(a)
    ra = rp + m
    rf = rp - 1.25 * m
    inv = lambda t: math.tan(t) - t
    psi = math.pi / (2 * z)

    def half(r):  # half tooth angle at radius r
        r = max(r, rb)
        return psi + inv(a) - inv(math.acos(rb / r))

    r0 = max(rf, rb)
    rs = [r0 + (ra - r0) * i / n for i in range(n + 1)]
    pts = []
    for i in range(z):
        c = 2 * math.pi * i / z
        if rf < rb:
            pts.append((rf * math.cos(c - half(rb)), rf * math.sin(c - half(rb))))
        for r in rs:                                  # rising flank
            t = c - half(r)
            pts.append((r * math.cos(t), r * math.sin(t)))
        t0, t1 = c - half(ra), c + half(ra)          # tip arc
        for k in range(1, 4):
            t = t0 + (t1 - t0) * k / 4
            pts.append((ra * math.cos(t), ra * math.sin(t)))
        for r in reversed(rs):                        # falling flank
            t = c + half(r)
            pts.append((r * math.cos(t), r * math.sin(t)))
        if rf < rb:
            pts.append((rf * math.cos(c + half(rb)), rf * math.sin(c + half(rb))))
        ta = c + half(r0)                             # root arc to the next tooth
        tb = c + 2 * math.pi / z - half(r0)
        for k in range(1, 4):
            t = ta + (tb - ta) * k / 4
            pts.append((rf * math.cos(t), rf * math.sin(t)))
    return pts


def gear_body(m, z, h, alpha=20.0):
    return cq.Workplane("XY").polyline(gear_profile(m, z, alpha)).close().extrude(h)


def bolt_circle(n, bcd):
    return [(bcd / 2 * math.cos(2 * math.pi * i / n), bcd / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------------------------------------------------------------- the rebuilds
def r_0f27beedee():      # five-tiered front step
    n, rise, depth, width = 5, 170.0, 300.0, 1200.0
    pts = [(0, 0)]
    for k in range(1, n + 1):
        pts += [((k - 1) * depth, k * rise), (k * depth, k * rise)]
    pts += [(n * depth, 0)]
    # profile in XZ, extruded along +Y
    return cq.Workplane("XZ").polyline(pts).close().extrude(-width)


def r_5c60c7a001():      # smooth shaft, six sections
    secs = [(10, 40), (15, 30), (20, 40), (40, 10), (30, 20), (25, 25)]
    wp, z = None, 0.0
    for d, L in secs:
        s = cq.Workplane("XY").workplane(offset=z).circle(d / 2).extrude(L)
        wp = s if wp is None else wp.union(s)
        z += L
    return wp


def r_da772a2e0b():      # connecting rod
    t, c, D, h, w = 3.0, 29.0, 7.0, 3.0, 3.0
    body = (cq.Workplane("XY").pushPoints([(-c / 2, 0), (c / 2, 0)]).circle(D / 2).extrude(t)
            .union(cq.Workplane("XY").rect(c, w).extrude(t)))
    return body.cut(cq.Workplane("XY").pushPoints([(-c / 2, 0), (c / 2, 0)]).circle(h / 2).extrude(t))


def r_dc935d877e():      # rectangular drawer
    L, W, H, t = 500.0, 300.0, 150.0, 20.0
    box = cq.Workplane("XY").box(L, W, H, centered=False)
    cav = cq.Workplane("XY").box(L - 2 * t, W - 2 * t, H - t, centered=False).translate((t, t, t))
    return box.cut(cav)


def r_0603c53148():      # round mounting flange
    OD, T, BCD, hd, n, bore = 107.156, 21.034, 87.312, 9.922, 4, 49.213
    f = cq.Workplane("XY").circle(OD / 2).circle(bore / 2).extrude(T)
    return f.cut(cq.Workplane("XY").pushPoints(bolt_circle(n, BCD)).circle(hd / 2).extrude(T))


def r_067a9a8726():      # high-profile external-hex flange nut
    hole, H, FD, FT, AF = 18.0, 27.0, 34.0, 5.0, 27.0
    hexh = H - FT
    nut = (cq.Workplane("XY").circle(FD / 2).extrude(FT)
           .union(cq.Workplane("XY").workplane(offset=FT).polygon(6, AF / math.cos(math.pi / 6)).extrude(hexh)))
    return nut.cut(cq.Workplane("XY").circle(hole / 2).extrude(H))


def r_14da78600e():      # disc spring -- rejected, 0.948
    OD, ID, H, t = 8.0, 4.2, 0.6, 0.4
    ri, ro = ID / 2, OD / 2
    sec = [(ri, H - t), (ri, H), (ro, t), (ro, 0)]
    return cq.Workplane("XZ").polyline(sec).close().revolve(360, (0, 0, 0), (0, 1, 0))


def r_893b9137ff():      # lego brick 2x4
    u, H, t = 8.0, 9.6, 1.6
    rows, cols = 2, 4
    X, Y = cols * u, rows * u
    body = cq.Workplane("XY").box(X, Y, H, centered=False)
    body = body.cut(cq.Workplane("XY").box(X - 2 * t, Y - 2 * t, H - t, centered=False).translate((t, t, 0)))
    studs = [(4 + 8 * i, 4 + 8 * j) for i in range(cols) for j in range(rows)]
    body = body.union(cq.Workplane("XY").workplane(offset=H).pushPoints(studs).circle(2.4).extrude(1.6))
    tubes = [(8 + 8 * i, 8 + 8 * j) for i in range(cols - 1) for j in range(rows - 1)]
    tube = (cq.Workplane("XY").pushPoints(tubes).circle(3.2).circle(2.4).extrude(H - t))
    return body.union(tube)


def r_08d2da3057():      # spur gear with hub
    m, z, fw, hubD, hubW, shaft = 1.0, 45, 6.0, 16.0, 6.0, 8.0
    g = gear_body(m, z, fw).union(cq.Workplane("XY").workplane(offset=fw).circle(hubD / 2).extrude(hubW))
    return g.cut(cq.Workplane("XY").circle(shaft / 2).extrude(fw + hubW))


def r_53b5d25579():      # socket weld flange
    OD, FT, TH, bore = 130.0, 17.5, 22.0, 41.0
    neckD, neckH, sockD, sockDepth = 65.0, 2.5, 49.5, 16.0
    rfD, rfT, BCD, hd, n = 73.0, 2.0, 98.5, 16.0, 4
    body = (cq.Workplane("XY").circle(rfD / 2).extrude(rfT)
            .union(cq.Workplane("XY").workplane(offset=rfT).circle(OD / 2).extrude(FT))
            .union(cq.Workplane("XY").workplane(offset=rfT + FT).circle(neckD / 2).extrude(neckH)))
    body = body.cut(cq.Workplane("XY").circle(bore / 2).extrude(TH))
    body = body.cut(cq.Workplane("XY").workplane(offset=TH - sockDepth).circle(sockD / 2).extrude(sockDepth))
    return body.cut(cq.Workplane("XY").pushPoints(bolt_circle(n, BCD)).circle(hd / 2).extrude(TH))


# backups
def r_aad4a0fbad():      # hex nut
    AF, T, hole = 13.0, 10.0, 8.0
    return (cq.Workplane("XY").polygon(6, AF / math.cos(math.pi / 6)).extrude(T)
            .cut(cq.Workplane("XY").circle(hole / 2).extrude(T)))


def r_1b9f95801c():      # water cup
    D, H, t = 80.0, 120.0, 2.0
    return (cq.Workplane("XY").circle(D / 2).extrude(H)
            .cut(cq.Workplane("XY").workplane(offset=t).circle(D / 2 - t).extrude(H - t)))


def r_c7ccc5660f():      # shaft with spur gear
    sd, sl, m, z, gh = 16.0, 30.0, 1.0, 20, 20.0
    return (cq.Workplane("XY").circle(sd / 2).extrude(sl)
            .union(gear_body(m, z, gh).translate((0, 0, sl))))


def r_b849a4d94e():      # rear drive shaft (flanges inside the 1000 mm, tube bore through) -- rejected, 0.851
    L, OD, ID, FD, FT, hd, BCD, n = 1000.0, 50.0, 40.0, 100.0, 20.0, 10.0, 80.0, 4
    tube = cq.Workplane("XY").circle(OD / 2).extrude(L)
    fl = cq.Workplane("XY").circle(FD / 2).extrude(FT)
    fl = fl.cut(cq.Workplane("XY").pushPoints(bolt_circle(n, BCD)).circle(hd / 2).extrude(FT))
    s = tube.union(fl).union(fl.translate((0, 0, L - FT)))
    return s.cut(cq.Workplane("XY").circle(ID / 2).extrude(L))


if __name__ == "__main__":
    OUT = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    for name, fn in sorted(globals().items()):
        if name.startswith("r_") and callable(fn):
            rid = name[2:]
            if only and rid not in only:
                continue
            shape = fn()
            vol = shape.val().Volume()
            bb = shape.val().BoundingBox()
            cq.exporters.export(shape, str(OUT / f"{rid}.step"))
            print(f"{rid}: volume {vol:,.3f} mm3  bbox {bb.xlen:.3f} x {bb.ylen:.3f} x {bb.zlen:.3f}")
