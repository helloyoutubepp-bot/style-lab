"""Structural layout gate; a pass is not semantic visual approval."""
import json, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
IDS={"ref-20261210-69f5","ref-20261210-53a3","ref-20261210-ae02","ref-20261210-90d0","ref-20261210-27a8","ref-20261210-4d8a"}
def main():
 errors=[]; pending=[]
 for rid in sorted(IDS):
  d=ROOT/"assets/plates"/rid; jp=d/"visual-blueprint.json"; sp=d/"layout-wireframe.svg"
  if not jp.exists() and not sp.exists(): continue
  if not jp.exists() or not sp.exists(): errors.append(rid+": missing blueprint/wireframe"); continue
  b=json.loads(jp.read_text()); c=b["canvas"]; w,h=c["width_px"],c["height_px"]
  if abs(c["aspect_ratio"]-w/h)>0.0001: errors.append(rid+": aspect ratio mismatch")
  lr=b.get("layout_review")
  if not lr: errors.append(rid+": missing layout_review"); continue
  if lr["wireframe_canvas"]!={"width_px":w,"height_px":h,"viewBox":"0 0 "+str(w)+" "+str(h)}: errors.append(rid+": wireframe metadata mismatch")
  names=[x["element"] for x in b["positive_space_map"]]; known=set(names)|{x["element"] for x in b["layer_stack"]}
  if len(names)!=len(set(names)): errors.append(rid+": duplicate element names")
  if [x["z_order"] for x in b["layer_stack"]]!=list(range(len(b["layer_stack"]))): errors.append(rid+": invalid z-order")
  for el in b["positive_space_map"]:
   q=el["normalized_box"]
   if not (0<=q["x1"]<q["x2"]<=100 and 0<=q["y1"]<q["y2"]<=100): errors.append(rid+": invalid bounds "+el["element"])
   for target in el["overlaps_layers"]:
    if target not in known or target==el["element"] or target.lower() in {"overlays or intersects earlier layers","adjacent elements and canvas edge"}: errors.append(rid+": invalid/generic overlap target "+target)
  required={"top-left","top-center","top-right","middle-left","center","middle-right","bottom-left","bottom-center","bottom-right"}
  if {x["region"] for x in b["density_and_geometry"]["regional_density"]}!=required: errors.append(rid+": density grid incomplete")
  if lr["human_visual_signoff"]!="approved": pending.append(rid)
  try:
   root=ET.parse(sp).getroot()
   if root.attrib.get("width")!=str(w) or root.attrib.get("height")!=str(h) or root.attrib.get("viewBox","").split()!=["0","0",str(w),str(h)]: errors.append(rid+": SVG native geometry mismatch")
  except Exception as e: errors.append(rid+": invalid SVG "+str(e))
 if not pending and not errors: print("No audited session references found in this branch.")
 if errors: raise SystemExit("LAYOUT FIDELITY GATE FAILED:\\n"+"\\n".join(errors))
 print("Layout Fidelity Gate structural checks passed for "+str(len(IDS))+" references.")
 if pending: print("Human visual sign-off pending: "+", ".join(pending))
 print("Structural pass is not semantic approval.")
if __name__=="__main__": main()
