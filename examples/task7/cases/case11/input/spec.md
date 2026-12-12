# hex nut

A hex nut consists of an external hexagonal prism body (**nut_body**) and a central cylindrical inner hole (**through_hole**) cut through the full nut thickness. The nut is defined by across_flats, nut_thickness, and a through-hole defined by hole_diameter and hole_cut_depth (set to cut through the body). If no hex size is provided, across_flats is set by an ISO default proportion relative to the hole diameter for a generic nut.

## Key parameters

- **nut_body**
  - hole_diameter = 8 mm
  - nut_thickness = 10 mm
  - across_flats = 13 mm (default, proportional to hole_diameter)
  - across_corners = across_flats / cos(30 degree) = 13 mm / 0.8660254038 = 15.011 mm
- **through_hole**
  - hole_diameter = 8 mm
  - hole_cut_depth = 30 mm
