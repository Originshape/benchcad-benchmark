# five-tiered front step

A five-tiered front step modeled as a single prismatic staircase solid. Substructures: (1) stair_profile_2d defined by number_of_steps, step_riser, step_depth, total_rise, total_run; (2) extrusion defined by step_width, extrusion_direction. Create a 2D side profile of 5 risers and 5 treads, then extrude the profile across the full step_width.

## Key parameters

- **stair_profile_2d**
  - number_of_steps = 5
  - step_riser = 170.0 mm
  - step_depth = 300.0 mm
  - total_rise = number_of_steps * step_riser = 850.0 mm
  - total_run = number_of_steps * step_depth = 1500.0 mm
  - profile_origin = (0.0 mm, 0.0 mm)
  - tread_direction = +X
  - rise_direction = +Z
- **extrusion**
  - step_width = 1200.0 mm
  - extrusion_direction = +Y
  - extrusion_start_plane = Y = 0.0 mm
  - extrusion_end_plane = Y = step_width = 1200.0 mm
