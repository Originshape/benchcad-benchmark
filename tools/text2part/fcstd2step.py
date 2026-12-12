# FCStd -> STEP for the T7 references. Run with FreeCAD's own interpreter
# (freecadcmd takes no script arguments, so the paths come from the environment):
#
#   FC_IN_DIR=<dir of <id>.FCStd> FC_OUT_DIR=<dir> FC_IDS="id1 id2 ..." \
#       /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd tools/text2part/fcstd2step.py
#
# Exports the PartDesign Body's stored shape (its Tip) of every <id>.FCStd to
# <id>.step WITHOUT recomputing -- the geometry the authors saved, not what this
# FreeCAD version would rebuild from the features -- and prints volume / bbox /
# solid count / validity. A file with more or less than one Body is skipped.
# Check first that a file holds no Python feature (Document.xml without
# FeaturePython / Proxy): opening one would import the module it names.
import os

import FreeCAD
import Part  # noqa: F401

src, dst = os.environ["FC_IN_DIR"], os.environ["FC_OUT_DIR"]
for rid in os.environ["FC_IDS"].split():
    doc = FreeCAD.openDocument(os.path.join(src, rid + ".FCStd"))
    bodies = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]
    if len(bodies) != 1:
        print(f"{rid}: {len(bodies)} bodies -- skipped")
        FreeCAD.closeDocument(doc.Name)
        continue
    body = bodies[0]
    s = body.Shape
    tip = body.Tip.Name if body.Tip else None
    errs = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    bb = s.BoundBox
    s.exportStep(os.path.join(dst, rid + ".step"))
    print(f"{rid}: tip={tip} solids={len(s.Solids)} valid={s.isValid()} vol={s.Volume:,.3f} "
          f"bbox={bb.XLength:.3f} x {bb.YLength:.3f} x {bb.ZLength:.3f} state_errors={errs}")
    FreeCAD.closeDocument(doc.Name)
