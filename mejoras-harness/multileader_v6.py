"""Plan labels as MULTILEADER, in the style the user drew in Planta Electrica.dwg, layer Multileader_ejemplo (E-130).

The sample (handle A6AFD): MULTILEADER, style Standard, straight leader with no arrowhead (_None), horizontal landing
(dogleg), landing gap 0.15, text MTEXT Arial Narrow bold height 0.15, attachment "bottom of top line, underline top line"
(left and right 6: the first line sits on the landing, underlined; the next lines below), colours by layer.
The project scripts still draw every label as a leader polyline (target, landing, shelf end) plus TEXT lines, because
declutter_xref.py places them; this script runs LAST and turns each of those labels into one MULTILEADER on the same
layer: the leader points at the same target, the landing at the same place, the text on the same side.
Texts with a colour (system labels) keep it inline (\\C<aci>). Runs again without harm: files already converted have no
leader polylines left. usage: multileader_v6.py <plans folder> <files, comma separated>
"""
import sys, ezdxf
from ezdxf.math import Vec2
from ezdxf.render import mleader
from ezdxf.render.arrows import ARROWS

P, FILES = sys.argv[1], sys.argv[2].split(",")
ANNO = "291-E-ANNO-IDEN"
CH, GAP, DOGLEG = 0.15, 0.15, 0.5   # sample: char height, landing gap; dogleg of the Standard style family
FONT = "\\fArial Narrow|b1|i0|c0|p34;"
ATT = mleader.HorizontalConnection.bottom_of_top_line_underline
BYLAYER = -1073741824   # raw colour value ByLayer (0xC0000000)


def esc(s):
    return s.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


for f in FILES:
    path = f"{P}/{f}.dxf"; d = ezdxf.readfile(path); ms = d.modelspace()
    texts = [t for t in ms.query("TEXT") if t.dxf.layer == ANNO]
    leaders = []
    for pl in ms.query("LWPOLYLINE"):
        if pl.dxf.layer != ANNO or pl.closed: continue
        pts = [tuple(p[:2]) for p in pl.get_points()]
        if len(pts) >= 3 and abs(pts[-1][1] - pts[-2][1]) < 1e-6: leaders.append((pl, pts))
    owner = {}
    for t in texts:   # same rule as declutter_xref.py: the text belongs to the shelf it sits on or hangs from
        best = None
        for i, (pl, pts) in enumerate(leaders):
            (ex, ey), (sx2, _) = pts[-2], pts[-1]
            lo, hi = min(ex, sx2), max(ex, sx2)
            if lo - 0.3 <= t.dxf.insert.x <= hi + 0.3 and abs(t.dxf.insert.y - ey) < 1.7:
                score = abs(t.dxf.insert.x - (lo + 0.1)) + 2 * abs(t.dxf.insert.y - ey)
                if best is None or score < best[0]: best = (score, i)
        if best: owner.setdefault(best[1], []).append(t)
    n = 0
    for i, mine in owner.items():
        pl, pts = leaders[i]
        mine.sort(key=lambda t: -t.dxf.insert.y)
        parts = []
        for t in mine:
            c = t.dxf.get("color", 256)
            parts.append((f"\\C{c};" if c != 256 else "") + esc(t.dxf.text))
        content = "\\A1;{" + FONT + "\\C256;" + "\\P".join(parts) + "}"
        right = pts[-1][0] > pts[-2][0]   # text on the right of the landing: the leader joins its left side
        ml = ms.add_multileader_mtext("Standard", dxfattribs={"layer": ANNO})
        # E-144 (user): labels on the left are right aligned (they end on the column), labels on the right left aligned
        ml.set_content(content, char_height=CH, alignment=mleader.TextAlignment.left if right else mleader.TextAlignment.right)
        ml.set_connection_properties(landing_gap=GAP, dogleg_length=DOGLEG)
        ml.set_connection_types(left=ATT, right=ATT)
        ml.set_arrow_properties(name=ARROWS.none, size=0.18)
        ml.add_leader_line(mleader.ConnectionSide.left if right else mleader.ConnectionSide.right, [Vec2(pts[0])] + [Vec2(p) for p in pts[1:-2]])
        landing = Vec2(pts[-2])
        ml.build(insert=landing + Vec2(DOGLEG + GAP if right else -(DOGLEG + GAP), 0))
        # sample: ByBlock on a ByBlock entity = colour 7; here the layer gives it (291-E-ANNO-IDEN is 7): same look, follows the layer
        ml.multileader.dxf.leader_line_color = ml.multileader.dxf.text_color = BYLAYER
        ml.context.mtext.color = BYLAYER
        for L in ml.context.leaders:
            for ln in L.lines: ln.color = BYLAYER   # the builder copies ByBlock of the style into every leader line
        last = Vec2(ml.context.leaders[0].last_leader_point)
        dv = landing - last
        if dv.magnitude > 1e-6:   # move the content and landing onto the drawn landing; the leader target stays
            ml.context.base_point += dv; ml.context.plane_origin += dv
            if ml.context.mtext: ml.context.mtext.insert += dv
            for L in ml.context.leaders: L.last_leader_point += dv
        ms.delete_entity(pl)
        for t in mine: ms.delete_entity(t)
        n += 1
    d.saveas(path)
    print(f, "multileaders", n, "| textos sueltos en", ANNO, len([t for t in ms.query("TEXT") if t.dxf.layer == ANNO]))
